from fastapi.testclient import TestClient


def test_health_check_returns_ok(client: TestClient) -> None:
    """Verifica que GET /health responda 200 con el estado operativo."""
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "Glam Tracker API"


def test_protected_route_without_token_returns_401(client: TestClient) -> None:
    """Verifica que las excepciones propias se traduzcan a respuestas HTTP."""
    response = client.get("/api/v1/products")

    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"
