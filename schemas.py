"""
Phase 1: FastAPI Ticket Creation API
--------------------------------------
Pydantic models used to validate incoming requests and shape outgoing
responses.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class TicketCreate(BaseModel):
    """What the customer submits."""
    customer_name: Optional[str] = Field(default=None, examples=["Rahul Sharma"])
    customer_email: Optional[EmailStr] = Field(default=None, examples=["rahul@example.com"])
    message: str = Field(..., min_length=5, examples=[
        "My payment got deducted twice but the order is not showing in my account. This is really frustrating!"
    ])


class TicketOut(BaseModel):
    """What the API returns after the full pipeline runs."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    customer_name: Optional[str]
    customer_email: Optional[str]
    message: str

    sentiment_label: Optional[str]
    sentiment_score: Optional[float]

    category: Optional[str]
    category_score: Optional[float]

    priority: Optional[str]
    department: Optional[str]

    ai_response: Optional[str]
    status: str
    created_at: datetime
