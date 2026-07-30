"""
Phase 2: PostgreSQL Integration
--------------------------------
SQLAlchemy ORM model that defines the `tickets` table.
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, DateTime, Text
from app.database import Base


def generate_ticket_id():
    """Generates a short, unique, human-friendly ticket id e.g. TCK-3F9A2B1C"""
    return f"TCK-{uuid.uuid4().hex[:8].upper()}"


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(String, primary_key=True, default=generate_ticket_id, index=True)

    customer_name = Column(String, nullable=True)
    customer_email = Column(String, nullable=True)
    message = Column(Text, nullable=False)

    sentiment_label = Column(String, nullable=True)
    sentiment_score = Column(Float, nullable=True)

    category = Column(String, nullable=True)
    category_score = Column(Float, nullable=True)

    priority = Column(String, nullable=True)          # LOW / MEDIUM / HIGH / URGENT
    department = Column(String, nullable=True)         # auto-assigned department

    ai_response = Column(Text, nullable=True)          # AI-generated acknowledgement
    status = Column(String, default="OPEN")             # OPEN / IN_PROGRESS / RESOLVED

    created_at = Column(DateTime, default=datetime.utcnow)
