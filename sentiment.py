"""
Phase 3: Pre-trained Sentiment Analysis Model
------------------------------------------------
Loads a pre-trained DistilBERT sentiment model once at startup and
exposes a simple function to analyze ticket text.
"""

from transformers import pipeline

# Loaded once when the app starts (not per-request) so requests stay fast.
sentiment_model = pipeline(
    "sentiment-analysis",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english",
)


def analyze_sentiment(text: str) -> dict:
    """
    Returns: {"label": "POSITIVE" | "NEGATIVE", "score": float}
    """
    result = sentiment_model(text[:512])[0]  # truncate very long messages
    return {
        "label": result["label"],
        "score": round(float(result["score"]), 4),
    }
