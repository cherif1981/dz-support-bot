"""Normalization helpers for Arabic, French and Algerian Darija/Arabizi."""
import re
import unicodedata

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
ARABIC_CHAR_MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه",
    "ؤ": "و", "ئ": "ي", "گ": "ق",
})

# A deliberately small starter lexicon; extend it with real customer messages.
ARABIZI_MAP = {
    "ch7al": "prix", "chhal": "prix", "bch7al": "prix",
    "wach": "question", "wesh": "question", "win": "ou",
    "wéne": "ou", "kifach": "comment", "3lah": "pourquoi",
    "3andkom": "disponible", "kayen": "disponible",
    "ma kayench": "indisponible", " livraison": " livraison",
    "saha": "merci", "baraka": "merci", "smahli": "excuse",
    "nheb": "veux", "hab": "veux", "rani": "je_suis",
}

def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text.lower()).translate(ARABIC_DIGITS)
    text = text.translate(ARABIC_CHAR_MAP)
    text = re.sub(r"[\u064b-\u065f\u0670]", "", text)
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    # Replace longer phrases first to avoid partial replacements.
    for source, target in sorted(ARABIZI_MAP.items(), key=lambda item: len(item[0]), reverse=True):
        text = re.sub(rf"(?<!\w){re.escape(source.strip())}(?!\w)", target, text)
    return text
