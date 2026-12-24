"""Rule-based sentiment baseline; not a substitute for a trained model."""
from app.language import normalize_text

NEGATIVE_TERMS = {
    "غاضب", "معصب", "عييت", "تعبت", "كارثه", "سيء", "ماشي مليح",
    "مقلق", "نشتكي", "شكوى", "نصب", "سرقتوني", "retard", "nul",
    "mauvais", "arnaque", "honte", "inadmissible", "catastrophe",
    "colere", "enerve", "remboursez", "jamais", "probleme",
    "rani", "m9ala9", "3yit", "khayeb", "machi مليح",
}
STRONG_PHRASES = {"اريد التحدث مع المسؤول", "نحب نهدر مع المسؤول", "je veux un responsable"}

def analyze_sentiment(message: str) -> tuple[str, float]:
    normalized = normalize_text(message)
    if any(normalize_text(phrase) in normalized for phrase in STRONG_PHRASES):
        return "negative", 0.95
    hits = sum(1 for term in NEGATIVE_TERMS if normalize_text(term) in normalized)
    if hits >= 2:
        return "negative", 0.85
    if hits == 1:
        return "negative", 0.65
    return "neutral", 0.5
