from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_endpoint():
    response = client.post(
        "/chat",
        json={"message": "Ch7al soum?", "customer_id": "test-api"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "price"
    assert "reply" in body


def test_chat_rejects_blank_message():
    response = client.post(
        "/chat",
        json={"message": "   ", "customer_id": "test-api"},
    )
    assert response.status_code == 422
