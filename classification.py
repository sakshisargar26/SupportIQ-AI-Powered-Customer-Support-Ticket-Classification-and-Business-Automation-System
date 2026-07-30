"""
Phase 4: Zero-shot Ticket Classification
--------------------------------------------
Uses facebook/bart-large-mnli to classify a ticket into one of several
predefined support categories WITHOUT needing labeled training data.
"""

from transformers import pipeline

classification_model = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",
)

CATEGORIES = [
    "Billing Issue",
    "Refund Request",
    "Technical Issue",
    "Account Access",
    "Product Inquiry",
    "Delivery / Shipping Issue",
    "General Complaint",
]


def classify_ticket(text: str) -> dict:
    """
    Returns: {"category": str, "score": float}
    """
    result = classification_model(text, candidate_labels=CATEGORIES)
    return {
        "category": result["labels"][0],
        "score": round(float(result["scores"][0]), 4),
    }
