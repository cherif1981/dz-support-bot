"""Rule-based customer intent detection for Algerian Arabic, French and Arabizi."""
from app.language import normalize_text

# Each intent has short, conservative phrases after normalization.
INTENT_PHRASES = {
    "price": [
        "prix", "price", "combien", "cout", "tarif", "ثمن",
        "قداه", "بشحال", "شحال",
    ],
    "delivery": [
        "livraison", "delivery", "توصيل", "نوصلو", "تبعتو",
        "يوصل", "تبعثو",
    ],
    "hours": [
        "horaire", "horaires", "وقتاش تفتحو", "وقتاش تسدو",
        "وقت العمل", "اوقات العمل", "open", "fermeture",
    ],
    "location": [
        "adresse", "address", "عنوان", "وين المحل", "وين راكم",
        "ou se trouve", "location",
    ],
    "availability": [
        "disponible", "كاين", "عندكم", "متوفر", "stock",
        "en stock",
    ],
}

def classify_intent(message: str) -> tuple[str | None, float]:
    """Return (intent, confidence); return no intent for empty or ambiguous input."""
    query = normalize_text(message)
    if not query:
        return None, 0.0

    scores: dict[str, float] = {}
    for intent, phrases in INTENT_PHRASES.items():
        matches = []
        for phrase in phrases:
            normalized = normalize_text(phrase)
            if normalized and f" {normalized} " in f" {query} ":
                matches.append(normalized)
        if matches:
            # One clear phrase is useful; independent matching phrases raise confidence.
            scores[intent] = min(0.96, 0.72 + 0.12 * (len(set(matches)) - 1))

    if not scores:
        return None, 0.0

    ranked = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)
    if len(ranked) > 1 and ranked[0][1] - ranked[1][1] < 0.15:
        return None, 0.0
    return ranked[0][0], ranked[0][1]
