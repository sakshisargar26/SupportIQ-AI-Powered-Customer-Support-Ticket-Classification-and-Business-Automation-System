"""
SupportIQ - Main FastAPI application
--------------------------------------
Wires together every phase of the pipeline:

Customer submits complaint
  -> FastAPI receives request               (Phase 1)
  -> Pydantic validates data                 (Phase 1)
  -> Sentiment model analyzes message        (Phase 3)
  -> Classification model detects category   (Phase 4)
  -> Business rules calculate priority       (Phase 5)
  -> Correct department auto-assigned        (Phase 6)
  -> Unique ticket ID generated              (Phase 2 - model default)
  -> AI generates acknowledgement response   (Phase 7)
  -> Complete ticket stored in PostgreSQL    (Phase 2)
  -> Customer receives ticket ID             (Phase 1 response)
  -> Support team sees ticket on dashboard   (Phase 8 - /static/index.html)
"""

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import engine, Base, get_db
from app import models, schemas, crud
from app.sentiment import analyze_sentiment
from app.classification import classify_ticket
from app.priority import calculate_priority
from app.department import assign_department
from app.response_generator import generate_response

# Phase 2: create tables if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SupportIQ",
    description="AI-Powered Customer Support Ticket Classification and Business Automation System",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Phase 8: serve the admin dashboard as static files at /dashboard
app.mount("/dashboard", StaticFiles(directory="static", html=True), name="dashboard")


@app.get("/")
def root():
    return {
        "message": "SupportIQ API is running",
        "docs": "/docs",
        "dashboard": "/dashboard",
    }


@app.post("/tickets", response_model=schemas.TicketOut)
def create_ticket(ticket: schemas.TicketCreate, db: Session = Depends(get_db)):
    """
    Full pipeline: sentiment -> classification -> priority -> department
    -> AI response -> save to PostgreSQL -> return ticket to customer.
    """
    # Phase 3
    sentiment = analyze_sentiment(ticket.message)

    # Phase 4
    classification = classify_ticket(ticket.message)
    category = classification["category"]

    # Phase 5
    priority = calculate_priority(sentiment, category, ticket.message)

    # Phase 6
    department = assign_department(category)

    # Create the DB row first so we get a generated ticket ID
    ticket_row = crud.create_ticket(db, {
        "customer_name": ticket.customer_name,
        "customer_email": ticket.customer_email,
        "message": ticket.message,
        "sentiment_label": sentiment["label"],
        "sentiment_score": sentiment["score"],
        "category": category,
        "category_score": classification["score"],
        "priority": priority,
        "department": department,
        "status": "OPEN",
    })

    # Phase 7 (needs the ticket ID, so runs after initial insert)
    ai_response = generate_response(
        ticket_id=ticket_row.id,
        category=category,
        department=department,
        priority=priority,
        customer_name=ticket.customer_name,
        message=ticket.message,
    )
    ticket_row.ai_response = ai_response
    db.commit()
    db.refresh(ticket_row)

    return ticket_row


@app.get("/tickets", response_model=List[schemas.TicketOut])
def list_tickets(
    department: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = Query(default=100, le=500),
    db: Session = Depends(get_db),
):
    """Used by the admin dashboard (Phase 8) to list/filter tickets."""
    return crud.get_tickets(db, department, priority, status, limit)


@app.get("/tickets/{ticket_id}", response_model=schemas.TicketOut)
def get_ticket(ticket_id: str, db: Session = Depends(get_db)):
    ticket = crud.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.patch("/tickets/{ticket_id}/status", response_model=schemas.TicketOut)
def update_status(ticket_id: str, status: str, db: Session = Depends(get_db)):
    valid_statuses = {"OPEN", "IN_PROGRESS", "RESOLVED"}
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"status must be one of {valid_statuses}")
    ticket = crud.update_ticket_status(db, ticket_id, status)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
