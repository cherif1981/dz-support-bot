"""Small FAQ matcher. Match normalized keyword groups with a confidence score."""
import json
from pathlib import Path
from app.language import normalize_text

def load_faq(path: str) -> list[dict]:
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)

def match_faq(message: str, faqs: list[dict]) -> tuple[dict | None, float]:
    query = normalize_text(message)
    if not query:
        return None, 0.0
    best_item, best_score = None, 0.0
    for item in faqs:
        keywords = [normalize_text(word) for word in item.get("keywords", [])]
        hits = [word for word in keywords if word and word in query]
        if not hits:
            continue
        # Reward multiple matched keywords while keeping score bounded.
        score = min(1.0, 0.45 + 0.25 * len(set(hits)))
        if score > best_score:
            best_item, best_score = item, score
    return best_item, best_score
