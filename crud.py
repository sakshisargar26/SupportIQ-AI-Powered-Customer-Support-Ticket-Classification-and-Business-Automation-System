"""
Database helper functions used by the API routes.
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from app import models


def create_ticket(db: Session, ticket_data: dict) -> models.Ticket:
    ticket = models.Ticket(**ticket_data)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def get_ticket(db: Session, ticket_id: str) -> models.Ticket | None:
    return db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()


def get_tickets(db: Session, department: str | None = None, priority: str | None = None,
                 status: str | None = None, limit: int = 100):
    query = db.query(models.Ticket)
    if department:
        query = query.filter(models.Ticket.department == department)
    if priority:
        query = query.filter(models.Ticket.priority == priority)
    if status:
        query = query.filter(models.Ticket.status == status)
    return query.order_by(desc(models.Ticket.created_at)).limit(limit).all()


def update_ticket_status(db: Session, ticket_id: str, status: str) -> models.Ticket | None:
    ticket = get_ticket(db, ticket_id)
    if ticket:
        ticket.status = status
        db.commit()
        db.refresh(ticket)
    return ticket
