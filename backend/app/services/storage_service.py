from typing import Protocol

from fastapi import UploadFile

from app.core.exceptions import NotImplementedFeatureError


class StorageService(Protocol):
    """Contrato de almacenamiento de imágenes (intercambiable entre disco local y S3)."""

    async def save_image(self, file: UploadFile, subdir: str = "") -> str:
        """Guarda una imagen y devuelve su URL o ruta pública."""
        ...

    def delete_image(self, file_url: str) -> None:
        """Elimina una imagen almacenada a partir de su URL."""
        ...


class LocalStorageService:
    """Implementación MVP para guardar imágenes en una carpeta local servida por FastAPI."""

    def __init__(self, upload_dir: str, max_upload_size_mb: int) -> None:
        self.upload_dir = upload_dir
        self.max_upload_size_mb = max_upload_size_mb

    async def save_image(self, file: UploadFile, subdir: str = "") -> str:
        """Valida tipo/tamaño, guarda el archivo en upload_dir y devuelve /uploads/..."""
        # TODO: Validar MIME/extensión y max_upload_size_mb, generar nombre UUID y guardar en disco.
        raise NotImplementedFeatureError("LocalStorageService.save_image no implementado todavía")

    def delete_image(self, file_url: str) -> None:
        """Elimina un archivo local correspondiente a file_url si existe."""
        # TODO: Resolver ruta segura dentro de upload_dir y eliminar el archivo.
        raise NotImplementedFeatureError("LocalStorageService.delete_image no implementado todavía")
