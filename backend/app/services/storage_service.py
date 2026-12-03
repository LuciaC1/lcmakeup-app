from pathlib import Path
from typing import Protocol
from uuid import uuid4

from fastapi import UploadFile

from app.core.exceptions import PayloadTooLargeError, UnsupportedMediaTypeError

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
EXTENSION_MAP = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


class StorageService(Protocol):
    """Contrato de almacenamiento de imágenes (intercambiable entre disco local y S3)."""

    async def save_image(self, file: UploadFile, subdir: str = "") -> str: ...
    def delete_image(self, file_url: str) -> None: ...


class LocalStorageService:
    """Implementación MVP para guardar imágenes en una carpeta local servida por FastAPI."""

    def __init__(self, upload_dir: str, max_upload_size_mb: int) -> None:
        self.upload_dir = upload_dir
        self.max_upload_size_mb = max_upload_size_mb

    async def save_image(self, file: UploadFile, subdir: str = "") -> str:
        """Valida tipo y tamaño, guarda con nombre UUID y devuelve /uploads/...."""
        # Validar tipo MIME
        if file.content_type not in ALLOWED_CONTENT_TYPES:
            raise UnsupportedMediaTypeError(
                f"Tipo de archivo no soportado: {file.content_type}. "
                f"Formatos permitidos: JPEG, PNG, WebP"
            )

        # Leer contenido y validar tamaño
        content = await file.read()
        max_bytes = self.max_upload_size_mb * 1024 * 1024
        if len(content) > max_bytes:
            raise PayloadTooLargeError(
                f"El archivo excede el tamaño máximo de {self.max_upload_size_mb} MB"
            )

        # Generar nombre seguro con UUID
        ext = EXTENSION_MAP[file.content_type]
        filename = f"{uuid4()}{ext}"

        # Crear directorio destino si no existe
        target_dir = Path(self.upload_dir)
        if subdir:
            target_dir = target_dir / subdir
        target_dir.mkdir(parents=True, exist_ok=True)

        # Escribir en disco
        filepath = target_dir / filename
        filepath.write_bytes(content)

        # Devolver URL relativa servida por StaticFiles
        if subdir:
            return f"/uploads/{subdir}/{filename}"
        return f"/uploads/{filename}"

    def delete_image(self, file_url: str) -> None:
        """Elimina un archivo local correspondiente a file_url si existe."""
        if not file_url:
            return
        # /uploads/products/xxx.jpg -> products/xxx.jpg
        relative = file_url.removeprefix("/uploads/").lstrip("/")
        base_dir = Path(self.upload_dir).resolve()
        filepath = (base_dir / relative).resolve()
        # Evita borrar archivos fuera de upload_dir (path traversal)
        if not filepath.is_relative_to(base_dir):
            return
        if filepath.is_file():
            filepath.unlink(missing_ok=True)
