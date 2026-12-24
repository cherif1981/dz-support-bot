"""Normalization helpers for Arabic, French and Algerian Darija/Arabizi."""
import re
import unicodedata

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
ARABIC_CHAR_MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه",
    "ؤ": "و", "ئ": "ي", "گ": "ق",
})

# Normalize common spellings to a small set of intent-friendly terms.
# Keep this list conservative: add variants only when they are unambiguous.
DARija_MAP = {
    # Price
    "ch7al": "prix", "chhal": "prix", "ch7el": "prix",
    "bch7al": "prix", "9adech": "prix", "9addach": "prix",
    "قداش": "prix", "شحال": "prix", "السعر": "prix", "سوم": "prix", "soum": "prix",
    # Availability and delivery
    "kayen": "disponible", "kayn": "disponible",
    "كاين": "disponible", "كاينين": "disponible",
    "3andkom": "disponible", "عندكم": "disponible",
    "ma kayench": "indisponible", "makayench": "indisponible",
    "ماكانش": "indisponible", "ما كاينش": "indisponible",
    "livraison": "livraison", "توصيل": "livraison",
    "التوصيل": "livraison", "تبعثو": "livraison",
    # Place / question words
    "wach": "question", "wesh": "question", "wech": "question",
    "واش": "question", "وين": "ou", "ويناه": "ou",
    "win": "ou", "winek": "ou", "wéne": "ou",
    "kifach": "comment", "كيفاش": "comment",
    "3lah": "pourquoi", "علاش": "pourquoi",
    # Conversation
    "saha": "merci", "صحا": "merci", "baraka": "merci",
    "smahli": "excuse", "سمحلي": "excuse",
    "nheb": "veux", "نحب": "veux", "hab": "veux",
    "rani": "je_suis",
}

def normalize_text(text: str) -> str:
    """Return a lowercase, accent-insensitive and dialect-normalized string."""
    text = unicodedata.normalize("NFKC", text.lower()).translate(ARABIC_DIGITS)
    text = text.translate(ARABIC_CHAR_MAP)
    text = re.sub(r"[\u064b-\u065f\u0670]", "", text)
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()

    # Replace longer expressions first (e.g. "ma kayench" before "kayen").
    for source, target in sorted(DARija_MAP.items(), key=lambda item: len(item[0]), reverse=True):
        pattern = rf"(?<!\w){re.escape(source)}(?!\w)"
        text = re.sub(pattern, target, text)
    return re.sub(r"\s+", " ", text).strip()
