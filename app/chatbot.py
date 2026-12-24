"""Business logic for the customer support assistant."""
import os
from app.database import save_message
from app.faq import load_faq, match_faq
from app.intent import classify_intent
from app.sentiment import analyze_sentiment

DEFAULT_HANDOFF = (
    "سمحلي، ما قدرتش نأكدلك المعلومة. نحول سؤالك لصاحب المحل باش يجاوبك. "
    "Merci, je transmets votre demande au responsable."
)
UPSET_HANDOFF = (
    "نعتذرلك على التجربة. نحول المحادثة مباشرة لصاحب المحل باش يتواصل معاك."
)

def answer_message(message: str, customer_id: str = "anonymous") -> dict:
    faq_path = os.getenv("FAQ_PATH", "data/faq.json")
    faqs = load_faq(faq_path)
    sentiment, sentiment_score = analyze_sentiment(message)

    intent, intent_confidence = classify_intent(message)
    item = next((faq for faq in faqs if faq.get("id") == intent), None)
    if item is not None:
        confidence = intent_confidence
    else:
        item, confidence = match_faq(message, faqs)

    handed_off, reason = False, None
    if sentiment == "negative" and sentiment_score >= 0.65:
        reply, handed_off, reason = UPSET_HANDOFF, True, "negative_sentiment"
    elif item is None or confidence < 0.65:
        reply, handed_off, reason = DEFAULT_HANDOFF, True, "low_confidence"
    else:
        reply = item["answer"]

    save_message(customer_id, message, reply, sentiment, handed_off, reason)
    return {
        "reply": reply,
        "handed_off": handed_off,
        "reason": reason,
        "matched_faq": item["id"] if item and not handed_off else None,
        "intent": intent,
        "confidence": round(confidence, 2),
        "sentiment": sentiment,
    }
