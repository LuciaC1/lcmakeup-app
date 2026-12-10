"""Tests de CRUD de productos, reglas de negocio y aislamiento entre usuarios."""

from datetime import date, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient

PRODUCT_PAYLOAD = {
    "name": "Base Mate",
    "brand": "Maybelline",
    "category": "base",
    "status": "sin_abrir",
}


def _create_product(
    client: TestClient,
    headers: dict[str, str],
    **overrides: object,
) -> dict:
    """Helper: crea un producto y devuelve su JSON."""
    payload = {**PRODUCT_PAYLOAD, **overrides}
    response = client.post("/api/v1/products", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()


# ── CRUD básico ────────────────────────────────────────────────


def test_create_product(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Crear un producto devuelve 201 con los datos completos."""
    data = _create_product(client, auth_headers)
    assert data["name"] == "Base Mate"
    assert data["brand"] == "Maybelline"
    assert data["category"] == "base"
    assert data["status"] == "sin_abrir"
    assert data["expires_at"] is None  # sin opened_at ni pao_months


def test_list_products(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Listar devuelve los productos del usuario actual."""
    _create_product(client, auth_headers)
    _create_product(client, auth_headers, name="Labial Rojo", category="labial")

    response = client.get("/api/v1/products", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_products_filter_by_category(client: TestClient, auth_headers: dict[str, str]) -> None:
    """El filtro por category funciona correctamente."""
    _create_product(client, auth_headers)
    _create_product(client, auth_headers, name="Labial Rojo", category="labial")

    response = client.get("/api/v1/products?category=labial", headers=auth_headers)
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 1
    assert products[0]["category"] == "labial"


def test_list_products_filter_by_status(client: TestClient, auth_headers: dict[str, str]) -> None:
    """El filtro por status funciona correctamente."""
    _create_product(client, auth_headers)
    _create_product(client, auth_headers, name="En Uso", status="en_uso", opened_at="2026-01-01")

    response = client.get("/api/v1/products?status=en_uso", headers=auth_headers)
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 1
    assert products[0]["status"] == "en_uso"


def test_list_products_pagination(client: TestClient, auth_headers: dict[str, str]) -> None:
    """La paginación con limit y offset funciona."""
    for i in range(5):
        _create_product(client, auth_headers, name=f"Producto {i}")

    response = client.get("/api/v1/products?limit=2&offset=0", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 2

    response = client.get("/api/v1/products?limit=2&offset=4", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_product_detail(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Obtener detalle de un producto específico."""
    product = _create_product(client, auth_headers)
    response = client.get(f"/api/v1/products/{product['id']}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == product["id"]


def test_get_nonexistent_product_returns_404(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Producto inexistente devuelve 404."""
    fake_id = str(uuid4())
    response = client.get(f"/api/v1/products/{fake_id}", headers=auth_headers)
    assert response.status_code == 404


def test_update_product_partial(client: TestClient, auth_headers: dict[str, str]) -> None:
    """PATCH actualiza solo los campos enviados."""
    product = _create_product(client, auth_headers)
    response = client.patch(
        f"/api/v1/products/{product['id']}",
        json={"name": "Base Hidratante"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Base Hidratante"
    assert response.json()["brand"] == "Maybelline"  # no cambió


def test_delete_product(client: TestClient, auth_headers: dict[str, str]) -> None:
    """DELETE elimina el producto y devuelve 204."""
    product = _create_product(client, auth_headers)
    response = client.delete(f"/api/v1/products/{product['id']}", headers=auth_headers)
    assert response.status_code == 204

    # Verificar que ya no existe
    response = client.get(f"/api/v1/products/{product['id']}", headers=auth_headers)
    assert response.status_code == 404


# ── Aislamiento entre usuarios ────────────────────────────────


def test_user_b_cannot_see_user_a_products(
    client: TestClient,
    auth_headers: dict[str, str],
    auth_headers_b: dict[str, str],
) -> None:
    """El usuario B no puede ver los productos del usuario A."""
    product = _create_product(client, auth_headers)

    response = client.get(f"/api/v1/products/{product['id']}", headers=auth_headers_b)
    assert response.status_code == 404


def test_user_b_cannot_update_user_a_products(
    client: TestClient,
    auth_headers: dict[str, str],
    auth_headers_b: dict[str, str],
) -> None:
    """El usuario B no puede editar los productos del usuario A."""
    product = _create_product(client, auth_headers)

    response = client.patch(
        f"/api/v1/products/{product['id']}",
        json={"name": "Hackeado"},
        headers=auth_headers_b,
    )
    assert response.status_code == 404


def test_user_b_cannot_delete_user_a_products(
    client: TestClient,
    auth_headers: dict[str, str],
    auth_headers_b: dict[str, str],
) -> None:
    """El usuario B no puede borrar los productos del usuario A."""
    product = _create_product(client, auth_headers)

    response = client.delete(f"/api/v1/products/{product['id']}", headers=auth_headers_b)
    assert response.status_code == 404


def test_user_b_list_does_not_include_user_a(
    client: TestClient,
    auth_headers: dict[str, str],
    auth_headers_b: dict[str, str],
) -> None:
    """El listado del usuario B no incluye productos del usuario A."""
    _create_product(client, auth_headers)

    response = client.get("/api/v1/products", headers=auth_headers_b)
    assert response.status_code == 200
    assert len(response.json()) == 0


# ── Cálculo de expires_at ──────────────────────────────────────


def test_expires_at_calculated_on_create(client: TestClient, auth_headers: dict[str, str]) -> None:
    """expires_at se calcula como opened_at + pao_months al crear."""
    data = _create_product(
        client,
        auth_headers,
        opened_at="2026-01-15",
        pao_months=6,
        status="en_uso",
    )
    assert data["expires_at"] == "2026-07-15"


def test_expires_at_null_when_missing_opened_at(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """expires_at es null si falta opened_at."""
    data = _create_product(client, auth_headers, pao_months=6)
    assert data["expires_at"] is None


def test_expires_at_null_when_missing_pao_months(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """expires_at es null si falta pao_months."""
    data = _create_product(client, auth_headers, opened_at="2026-01-01", status="en_uso")
    assert data["expires_at"] is None


def test_expires_at_recalculated_on_update(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """expires_at se recalcula al actualizar opened_at o pao_months."""
    product = _create_product(client, auth_headers, status="en_uso", opened_at="2026-01-01")
    assert product["expires_at"] is None  # sin pao_months

    # Agregar pao_months → debe calcular
    response = client.patch(
        f"/api/v1/products/{product['id']}",
        json={"pao_months": 12},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["expires_at"] == "2027-01-01"

    # Cambiar opened_at → recalcula
    response = client.patch(
        f"/api/v1/products/{product['id']}",
        json={"opened_at": "2026-06-01"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["expires_at"] == "2027-06-01"


def test_status_sin_abrir_with_opened_at_fails(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """No se puede crear un producto sin_abrir con fecha de apertura."""
    response = client.post(
        "/api/v1/products",
        json={
            **PRODUCT_PAYLOAD,
            "opened_at": "2026-01-01",
            "status": "sin_abrir",
        },
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_patch_status_sin_abrir_on_opened_product_fails(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """PATCH a status=sin_abrir falla si el producto guardado ya tiene opened_at."""
    product = _create_product(
        client,
        auth_headers,
        opened_at="2026-01-01",
        pao_months=6,
        status="en_uso",
    )
    response = client.patch(
        f"/api/v1/products/{product['id']}",
        json={"status": "sin_abrir"},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_patch_opened_at_on_sin_abrir_product_fails(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """PATCH agregando opened_at falla si el producto guardado está sin_abrir."""
    product = _create_product(client, auth_headers, status="sin_abrir")
    response = client.patch(
        f"/api/v1/products/{product['id']}",
        json={"opened_at": "2026-01-01"},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_patch_clearing_opened_at_clears_expires_at(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """PATCH limpiando opened_at a null recalcula expires_at a null."""
    product = _create_product(
        client,
        auth_headers,
        opened_at="2026-01-01",
        pao_months=6,
        status="en_uso",
    )
    assert product["expires_at"] == "2026-07-01"

    response = client.patch(
        f"/api/v1/products/{product['id']}",
        json={"opened_at": None},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["opened_at"] is None
    assert response.json()["expires_at"] is None


# ── Filtro /expiring ───────────────────────────────────────────


def test_expiring_products_filter(client: TestClient, auth_headers: dict[str, str]) -> None:
    """GET /products/expiring devuelve productos próximos a vencer."""
    today = date.today()

    # Producto que vence en 10 días (debería aparecer)
    _create_product(
        client,
        auth_headers,
        name="Próximo a vencer",
        opened_at=str(today - timedelta(days=170)),
        pao_months=6,
        status="en_uso",
    )

    # Producto que vence en 60 días (no debería con days=30)
    _create_product(
        client,
        auth_headers,
        name="Vence después",
        opened_at=str(today),
        pao_months=2,
        status="en_uso",
    )

    response = client.get("/api/v1/products/expiring?days=15", headers=auth_headers)
    assert response.status_code == 200
    products = response.json()
    # Solo el que vence en ~10 días debería aparecer
    names = [p["name"] for p in products]
    assert "Próximo a vencer" in names
    assert "Vence después" not in names


def test_expiring_default_30_days(client: TestClient, auth_headers: dict[str, str]) -> None:
    """GET /products/expiring sin parámetro usa 30 días por defecto."""
    response = client.get("/api/v1/products/expiring", headers=auth_headers)
    assert response.status_code == 200


# ── Validación de enums ────────────────────────────────────────


def test_invalid_category_returns_422(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Categoría inválida devuelve 422."""
    response = client.post(
        "/api/v1/products",
        json={**PRODUCT_PAYLOAD, "category": "inventada"},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_invalid_status_returns_422(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Estado inválido devuelve 422."""
    response = client.post(
        "/api/v1/products",
        json={**PRODUCT_PAYLOAD, "status": "destruido"},
        headers=auth_headers,
    )
    assert response.status_code == 422
