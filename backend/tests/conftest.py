from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Cliente HTTP de pruebas para la aplicación FastAPI."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def db_session() -> Generator[None, None, None]:
    """Fixture base para sesión de base de datos aislada en tests de integración."""
    # TODO: Conectar a base de datos de test, abrir transacción con rollback por test
    # y sobrescribir la dependencia app.dependency_overrides[get_db].
    yield None
