from pathlib import Path
from typing import Protocol
from uuid import uuid4

from fastapi import UploadFile

from app.core.exceptions import PayloadTooLargeError, UnsupportedMediaTypeError

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
EXTENSION_MAP = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
CHUNK_SIZE = 64 * 1024  # 64 KB por lectura para evitar cargar archivos gigantes en memoria


def _detect_image_content_type(header: bytes) -> str | None:
    """Detecta el tipo real de imagen a partir de sus magic bytes."""
    if header.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return "image/webp"
    return None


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
        """Valida MIME, magic bytes y tamaño por chunks; guarda con UUID y devuelve /uploads/..."""
        # Validar tipo MIME declarado
        if file.content_type not in ALLOWED_CONTENT_TYPES:
            raise UnsupportedMediaTypeError(
                f"Tipo de archivo no soportado: {file.content_type}. "
                f"Formatos permitidos: JPEG, PNG, WebP"
            )

        max_bytes = self.max_upload_size_mb * 1024 * 1024

        # Leer primer chunk para verificar magic bytes antes de escribir en disco
        first_chunk = await file.read(CHUNK_SIZE)
        detected_type = _detect_image_content_type(first_chunk)
        if detected_type is None or detected_type != file.content_type:
            raise UnsupportedMediaTypeError(
                "El contenido del archivo no corresponde a una imagen válida (JPEG, PNG o WebP)"
            )

        total_bytes = len(first_chunk)
        if total_bytes > max_bytes:
            raise PayloadTooLargeError(
                f"El archivo excede el tamaño máximo de {self.max_upload_size_mb} MB"
            )

        # Generar nombre seguro con UUID basado en el tipo real detectado
        ext = EXTENSION_MAP[detected_type]
        filename = f"{uuid4()}{ext}"

        target_dir = Path(self.upload_dir)
        if subdir:
            target_dir = target_dir / subdir
        target_dir.mkdir(parents=True, exist_ok=True)
        filepath = target_dir / filename

        # Escribir por chunks cortando inmediatamente si se supera el límite de tamaño
        try:
            with filepath.open("wb") as out_file:
                out_file.write(first_chunk)
                while True:
                    chunk = await file.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    total_bytes += len(chunk)
                    if total_bytes > max_bytes:
                        raise PayloadTooLargeError(
                            f"El archivo excede el tamaño máximo de {self.max_upload_size_mb} MB"
                        )
                    out_file.write(chunk)
        except Exception:
            filepath.unlink(missing_ok=True)
            raise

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
