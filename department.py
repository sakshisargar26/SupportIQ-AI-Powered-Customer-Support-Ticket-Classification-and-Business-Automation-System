"""
Phase 6: Department Auto-Assignment
--------------------------------------
Maps a classified category to the correct internal support department.
"""

CATEGORY_TO_DEPARTMENT = {
    "Billing Issue": "Billing & Payments",
    "Refund Request": "Billing & Payments",
    "Technical Issue": "Technical Support",
    "Account Access": "Account Security",
    "Product Inquiry": "Sales & Pre-sales",
    "Delivery / Shipping Issue": "Logistics",
    "General Complaint": "Customer Relations",
}


def assign_department(category: str) -> str:
    return CATEGORY_TO_DEPARTMENT.get(category, "General Support")
