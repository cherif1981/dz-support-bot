import pytest

from app.intent import classify_intent


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Ch7al soum?", "price"),
        ("قداش السعر؟", "price"),
        ("C'est combien?", "price"),
        ("Wach kayen livraison l Barika?", "delivery"),
        ("هل يوجد توصيل؟", "delivery"),
        ("وقتاش تفتحو؟", "hours"),
        ("Win rakom?", "location"),
        ("وين المحل؟", "location"),
        ("3andkom stock?", "availability"),
    ],
)
def test_detects_customer_intent(message, expected):
    intent, confidence = classify_intent(message)
    assert intent == expected
    assert confidence >= 0.72


def test_unknown_message_has_no_intent():
    assert classify_intent("bonjour") == (None, 0.0)


def test_empty_message_has_no_intent():
    assert classify_intent("   ") == (None, 0.0)
