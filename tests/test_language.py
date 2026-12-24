import pytest

from app.language import normalize_text


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Ch7al soum?", "prix prix"),
        ("Chhal had produit", "prix had produit"),
        ("9adech le prix", "prix le prix"),
        ("شحال السعر؟", "prix prix"),
        ("قداش سوم؟", "prix prix"),
        ("Wach kayen livraison?", "question disponible livraison"),
        ("هل كاين توصيل؟", "هل disponible livraison"),
        ("Win rakom?", "ou rakom"),
        ("وين راكم؟", "ou راكم"),
        ("Kifach nطلب؟", "comment nطلب"),
        ("Saha, merci!", "merci merci"),
    ],
)
def test_darija_and_arabizi_normalization(message, expected):
    assert normalize_text(message) == expected


def test_replacement_does_not_match_inside_a_word():
    assert normalize_text("ch7alou") == "ch7alou"


def test_arabic_diacritics_and_digits_are_normalized():
    assert normalize_text("شَحَال ١٠٠؟") == "prix 100"
