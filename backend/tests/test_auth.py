"""Tests de autenticación: registro, login y /me."""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError as PydanticValidationError

from app.core.config import Settings


def test_register_success(client: TestClient) -> None:
    """Registro exitoso devuelve 201 con los datos del usuario (sin hash)."""
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "new@example.com", "password": "SecurePass123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert "id" in data
    assert "password_hash" not in data
    assert "password" not in data


def test_register_normalizes_email(client: TestClient) -> None:
    """El email se normaliza a minúsculas al registrar."""
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "Upper@Example.COM", "password": "SecurePass123"},
    )
    assert response.status_code == 201
    assert response.json()["email"] == "upper@example.com"


def test_register_duplicate_email_returns_409(client: TestClient) -> None:
    """Registrar un email duplicado devuelve 409 Conflict."""
    payload = {"email": "dup@example.com", "password": "SecurePass123"}
    client.post("/api/v1/auth/register", json=payload)
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409


def test_register_short_password_returns_422(client: TestClient) -> None:
    """Contraseña de menos de 8 caracteres devuelve 422."""
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "short@example.com", "password": "1234567"},
    )
    assert response.status_code == 422


def test_login_success(client: TestClient) -> None:
    """Login exitoso devuelve un token JWT."""
    client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "password": "SecurePass123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "SecurePass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password_returns_401(client: TestClient) -> None:
    """Contraseña incorrecta devuelve 401 con mensaje genérico."""
    client.post(
        "/api/v1/auth/register",
        json={"email": "wrong@example.com", "password": "SecurePass123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "wrong@example.com", "password": "WrongPassword"},
    )
    assert response.status_code == 401
    # El mensaje no debe revelar si el email existe
    detail = response.json()["detail"].lower()
    assert "email" not in detail or "contraseña" in detail


def test_login_nonexistent_email_returns_401(client: TestClient) -> None:
    """Email inexistente devuelve 401 sin revelar que no existe."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "ghost@example.com", "password": "SomePassword123"},
    )
    assert response.status_code == 401


def test_me_with_valid_token(client: TestClient, auth_headers: dict[str, str]) -> None:
    """GET /me con token válido devuelve los datos del usuario."""
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "password_hash" not in data


def test_me_without_token_returns_401(client: TestClient) -> None:
    """GET /me sin token devuelve 401."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_me_with_invalid_token_returns_401(client: TestClient) -> None:
    """GET /me con token inválido devuelve 401."""
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-token-here"},
    )
    assert response.status_code == 401


def test_register_password_over_72_bytes_returns_422(client: TestClient) -> None:
    """Contraseña mayor a 72 bytes (límite de bcrypt) devuelve 422."""
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "long@example.com", "password": "a" * 73},
    )
    assert response.status_code == 422


def test_register_multibyte_password_over_72_bytes_returns_422(client: TestClient) -> None:
    """Contraseña UTF-8 con menos de 72 caracteres pero más de 72 bytes devuelve 422."""
    # 'ñ' ocupa 2 bytes en UTF-8: 40 caracteres = 80 bytes
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "utf8@example.com", "password": "ñ" * 40},
    )
    assert response.status_code == 422


def test_settings_requires_jwt_secret_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Settings debe fallar si JWT_SECRET_KEY no está definido en entorno."""
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with pytest.raises(PydanticValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]
