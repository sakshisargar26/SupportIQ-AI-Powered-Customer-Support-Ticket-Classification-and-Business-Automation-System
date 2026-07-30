"""
Phase 7: AI-generated Customer Response
--------------------------------------------
Generates a personalized acknowledgement message for the customer based
on sentiment, category and priority. Works fully offline using smart
templates. If you set OPENAI_API_KEY in .env, it will instead call
OpenAI to generate a more natural response -- fully optional.
"""

import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

APOLOGY_OPENERS = {
    "URGENT": "We're very sorry for the trouble this has caused and understand this needs immediate attention.",
    "HIGH": "We sincerely apologize for the inconvenience caused.",
    "MEDIUM": "Thank you for bringing this to our attention.",
    "LOW": "Thank you for reaching out to us.",
}

ETA_BY_PRIORITY = {
    "URGENT": "within the next 1 hour",
    "HIGH": "within 4 hours",
    "MEDIUM": "within 24 hours",
    "LOW": "within 2 business days",
}


def _template_response(ticket_id: str, category: str, department: str, priority: str, customer_name: str | None) -> str:
    name = customer_name or "there"
    opener = APOLOGY_OPENERS.get(priority, APOLOGY_OPENERS["MEDIUM"])
    eta = ETA_BY_PRIORITY.get(priority, "within 24 hours")

    return (
        f"Hi {name},\n\n"
        f"{opener}\n\n"
        f"Your ticket ({ticket_id}) regarding \"{category}\" has been received and "
        f"forwarded to our {department} team. Based on our priority assessment "
        f"(marked as {priority}), you can expect a response {eta}.\n\n"
        f"We appreciate your patience.\n\n"
        f"— SupportIQ Team"
    )


def _openai_response(ticket_id: str, category: str, department: str, priority: str,
                      customer_name: str | None, message: str) -> str:
    """Optional: use OpenAI to write a more natural acknowledgement."""
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)

    prompt = (
        f"Write a short, warm, professional customer support acknowledgement email.\n"
        f"Customer name: {customer_name or 'Customer'}\n"
        f"Ticket ID: {ticket_id}\n"
        f"Category: {category}\n"
        f"Assigned department: {department}\n"
        f"Priority: {priority}\n"
        f"Customer's original message: {message}\n"
        f"Keep it under 120 words. Sign off as 'SupportIQ Team'."
    )
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=250,
    )
    return completion.choices[0].message.content.strip()


def generate_response(ticket_id: str, category: str, department: str, priority: str,
                       customer_name: str | None, message: str) -> str:
    if OPENAI_API_KEY:
        try:
            return _openai_response(ticket_id, category, department, priority, customer_name, message)
        except Exception:
            # Fall back to template if the API call fails for any reason
            pass
    return _template_response(ticket_id, category, department, priority, customer_name)
