from app.faq import match_faq
from app.language import normalize_text

FAQS = [
    {"id": "price", "keywords": ["شحال", "prix", "ch7al"], "answer": "السعر..."},
    {"id": "delivery", "keywords": ["التوصيل", "livraison"], "answer": "التوصيل..."},
]

def test_arabizi_normalization():
    assert "prix" in normalize_text("ch7al had produit")

def test_faq_match_darija():
    item, score = match_faq("ch7al had produit", FAQS)
    assert item["id"] == "price"
    assert score >= 0.65

def test_no_match():
    item, score = match_faq("bonjour", FAQS)
    assert item is None
    assert score == 0.0
