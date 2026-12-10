"""Tests de subida de fotos de productos."""

import io
from pathlib import Path

from fastapi.testclient import TestClient

PRODUCT_PAYLOAD = {
    "name": "Labial Rojo",
    "brand": "MAC",
    "category": "labial",
    "status": "sin_abrir",
}


def _create_product(client: TestClient, headers: dict[str, str]) -> dict:
    """Helper: crea un producto de prueba."""
    response = client.post("/api/v1/products", json=PRODUCT_PAYLOAD, headers=headers)
    assert response.status_code == 201
    return response.json()


def _disk_path(upload_dir: Path, photo_url: str) -> Path:
    """Resuelve la ruta en disco dentro de upload_dir a partir de photo_url."""
    return upload_dir / photo_url.removeprefix("/uploads/")


def test_upload_photo_success(
    client: TestClient,
    auth_headers: dict[str, str],
    upload_dir: Path,
) -> None:
    """Subir una imagen JPEG válida actualiza photo_url y guarda el archivo con nombre UUID."""
    product = _create_product(client, auth_headers)

    fake_image = io.BytesIO(b"\xff\xd8\xff\xe0" + b"\x00" * 100)
    response = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("mi_foto_original.jpg", fake_image, "image/jpeg")},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["photo_url"] is not None
    assert data["photo_url"].startswith("/uploads/")
    assert "mi_foto_original" not in data["photo_url"]
    assert _disk_path(upload_dir, data["photo_url"]).is_file()


def test_upload_photo_replaces_previous(
    client: TestClient,
    auth_headers: dict[str, str],
    upload_dir: Path,
) -> None:
    """Subir una nueva foto reemplaza la anterior y la borra del disco."""
    product = _create_product(client, auth_headers)

    # Primera subida
    fake_image_1 = io.BytesIO(b"\xff\xd8\xff\xe0" + b"\x00" * 100)
    resp1 = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("photo1.jpg", fake_image_1, "image/jpeg")},
        headers=auth_headers,
    )
    url_1 = resp1.json()["photo_url"]
    assert _disk_path(upload_dir, url_1).is_file()

    # Segunda subida
    fake_image_2 = io.BytesIO(b"\xff\xd8\xff\xe0" + b"\x00" * 200)
    resp2 = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("photo2.jpg", fake_image_2, "image/jpeg")},
        headers=auth_headers,
    )
    url_2 = resp2.json()["photo_url"]

    assert url_1 != url_2
    assert not _disk_path(upload_dir, url_1).exists()
    assert _disk_path(upload_dir, url_2).is_file()


def test_delete_product_removes_photo_from_disk(
    client: TestClient,
    auth_headers: dict[str, str],
    upload_dir: Path,
) -> None:
    """Eliminar un producto con foto también borra su archivo del disco."""
    product = _create_product(client, auth_headers)

    fake_image = io.BytesIO(b"\xff\xd8\xff\xe0" + b"\x00" * 100)
    resp = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("photo.jpg", fake_image, "image/jpeg")},
        headers=auth_headers,
    )
    photo_path = _disk_path(upload_dir, resp.json()["photo_url"])
    assert photo_path.is_file()

    delete_resp = client.delete(f"/api/v1/products/{product['id']}", headers=auth_headers)
    assert delete_resp.status_code == 204
    assert not photo_path.exists()


def test_user_b_cannot_upload_photo_to_user_a_product(
    client: TestClient,
    auth_headers: dict[str, str],
    auth_headers_b: dict[str, str],
) -> None:
    """El usuario B no puede subir una foto a un producto del usuario A."""
    product = _create_product(client, auth_headers)

    fake_image = io.BytesIO(b"\xff\xd8\xff\xe0" + b"\x00" * 100)
    response = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("photo.jpg", fake_image, "image/jpeg")},
        headers=auth_headers_b,
    )
    assert response.status_code == 404


def test_upload_invalid_mime_type_returns_415(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Tipo MIME no soportado devuelve 415."""
    product = _create_product(client, auth_headers)

    fake_pdf = io.BytesIO(b"%PDF-1.4" + b"\x00" * 100)
    response = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("doc.pdf", fake_pdf, "application/pdf")},
        headers=auth_headers,
    )
    assert response.status_code == 415


def test_upload_spoofed_content_type_returns_415(
    client: TestClient,
    auth_headers: dict[str, str],
    upload_dir: Path,
) -> None:
    """Archivo no-imagen con Content-Type falsificado como image/jpeg devuelve 415."""
    product = _create_product(client, auth_headers)

    spoofed = io.BytesIO(b"esto no es un jpeg real, es texto plano")
    response = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("falso.jpg", spoofed, "image/jpeg")},
        headers=auth_headers,
    )
    assert response.status_code == 415
    assert list(upload_dir.rglob("*")) == []


def test_upload_too_large_returns_413(
    client: TestClient,
    auth_headers: dict[str, str],
    upload_dir: Path,
) -> None:
    """Archivo mayor a 5 MB devuelve 413 y no deja archivos parciales en disco."""
    product = _create_product(client, auth_headers)

    # Crear archivo de ~6 MB
    large_content = b"\xff\xd8\xff\xe0" + b"\x00" * (6 * 1024 * 1024)
    large_file = io.BytesIO(large_content)

    response = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("big.jpg", large_file, "image/jpeg")},
        headers=auth_headers,
    )
    assert response.status_code == 413
    # No deben quedar archivos parciales guardados
    saved_files = [p for p in upload_dir.rglob("*") if p.is_file()]
    assert saved_files == []


def test_upload_png_success(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Subir una imagen PNG es aceptado."""
    product = _create_product(client, auth_headers)

    fake_png = io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
    response = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("test.png", fake_png, "image/png")},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["photo_url"].endswith(".png")


def test_upload_webp_success(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Subir una imagen WebP con cabecera RIFF+WEBP válida es aceptado."""
    product = _create_product(client, auth_headers)

    fake_webp = io.BytesIO(b"RIFF\x00\x00\x00\x00WEBP" + b"\x00" * 100)
    response = client.post(
        f"/api/v1/products/{product['id']}/photo",
        files={"file": ("test.webp", fake_webp, "image/webp")},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["photo_url"].endswith(".webp")
