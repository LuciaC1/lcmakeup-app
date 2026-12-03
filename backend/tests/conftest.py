"""Fixtures compartidas para los tests de integración."""

import os
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Garantizar JWT_SECRET_KEY de prueba antes de cargar Settings en app.*
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-with-at-least-32-bytes!")

from app.api.deps import get_storage_service  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import create_app  # noqa: E402
from app.services.storage_service import LocalStorageService, StorageService  # noqa: E402

# URL de la base de datos de pruebas aislada (SQLite en memoria por defecto)
TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "sqlite:///:memory:",
)

_engine_kwargs: dict[str, object] = {}
if "sqlite" in TEST_DATABASE_URL:
    _engine_kwargs["connect_args"] = {"check_same_thread": False}
    if ":memory:" in TEST_DATABASE_URL:
        _engine_kwargs["poolclass"] = StaticPool

engine = create_engine(TEST_DATABASE_URL, **_engine_kwargs)

TestSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


@pytest.fixture(autouse=True)
def _setup_db() -> Generator[None, None, None]:
    """Crea todas las tablas antes de cada test y las borra al final."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Sesión de base de datos aislada por test."""
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


def _override_get_db() -> Generator[Session, None, None]:
    """Override de get_db que usa la DB de tests."""
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def upload_dir(tmp_path: Path) -> Path:
    """Directorio temporal para aislar archivos subidos durante los tests."""
    target = tmp_path / "uploads"
    target.mkdir(parents=True, exist_ok=True)
    return target


@pytest.fixture
def client(upload_dir: Path) -> Generator[TestClient, None, None]:
    """Cliente HTTP de pruebas con DB y almacenamiento de uploads aislados."""
    application = create_app()
    application.dependency_overrides[get_db] = _override_get_db

    def _override_storage() -> StorageService:
        return LocalStorageService(upload_dir=str(upload_dir), max_upload_size_mb=5)

    application.dependency_overrides[get_storage_service] = _override_storage

    with TestClient(application) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    """Helper: registra un usuario de prueba y devuelve headers con token."""
    email = "test@example.com"
    password = "TestPassword123"

    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers_b(client: TestClient) -> dict[str, str]:
    """Helper: segundo usuario para tests de aislamiento."""
    email = "other@example.com"
    password = "OtherPassword123"

    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
