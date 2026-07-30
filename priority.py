"""
Phase 5: Priority Automation Logic
--------------------------------------
Business rules that turn (sentiment + category + keywords) into a
priority level: LOW / MEDIUM / HIGH / URGENT
"""

URGENT_KEYWORDS = [
    "immediately", "urgent", "asap", "right now", "not working at all",
    "money deducted", "fraud", "scam", "legal action", "lawyer",
]

HIGH_PRIORITY_CATEGORIES = {"Refund Request", "Billing Issue", "Account Access"}


def calculate_priority(sentiment: dict, category: str, message: str) -> str:
    text = message.lower()
    is_negative = sentiment["label"] == "NEGATIVE"
    is_strong_negative = is_negative and sentiment["score"] >= 0.90
    has_urgent_keyword = any(k in text for k in URGENT_KEYWORDS)
    is_high_priority_category = category in HIGH_PRIORITY_CATEGORIES

    # URGENT: strong negative sentiment + explicit urgency signal
    if is_strong_negative and has_urgent_keyword:
        return "URGENT"

    # HIGH: strong negative sentiment on a sensitive category, or any urgent keyword
    if (is_strong_negative and is_high_priority_category) or has_urgent_keyword:
        return "HIGH"

    # MEDIUM: negative sentiment (mild) or sensitive category
    if is_negative or is_high_priority_category:
        return "MEDIUM"

    # LOW: neutral/positive tone, general inquiry
    return "LOW"
