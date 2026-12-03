from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User
from app.repositories.look_product_repository import LookProductRepository
from app.repositories.look_repository import LookRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.look_service import LookService
from app.services.product_service import ProductService
from app.services.storage_service import LocalStorageService, StorageService

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:  # noqa: B008
    """Provee el repositorio de usuarios."""
    return UserRepository(db)


def get_product_repository(db: Session = Depends(get_db)) -> ProductRepository:  # noqa: B008
    """Provee el repositorio de productos."""
    return ProductRepository(db)


def get_look_repository(db: Session = Depends(get_db)) -> LookRepository:  # noqa: B008
    """Provee el repositorio de looks."""
    return LookRepository(db)


def get_look_product_repository(
    db: Session = Depends(get_db),  # noqa: B008
) -> LookProductRepository:
    """Provee el repositorio de asociación look-producto."""
    return LookProductRepository(db)


def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repository),  # noqa: B008
) -> AuthService:
    """Inyecta AuthService con su repositorio."""
    return AuthService(user_repo)


def get_product_service(
    product_repo: ProductRepository = Depends(get_product_repository),  # noqa: B008
) -> ProductService:
    """Inyecta ProductService con su repositorio."""
    return ProductService(product_repo)


def get_look_service(
    look_repo: LookRepository = Depends(get_look_repository),  # noqa: B008
    look_product_repo: LookProductRepository = Depends(get_look_product_repository),  # noqa: B008
) -> LookService:
    """Inyecta LookService con sus repositorios."""
    return LookService(look_repo, look_product_repo)


def get_storage_service() -> StorageService:
    """Inyecta la implementación de almacenamiento de archivos configurada."""
    settings = get_settings()
    return LocalStorageService(
        upload_dir=settings.upload_dir,
        max_upload_size_mb=settings.max_upload_size_mb,
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),  # noqa: B008
    auth_service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> User:
    """Resuelve el usuario autenticado a partir del header Authorization Bearer."""
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Token de autenticación requerido")
    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise UnauthorizedError("Token expirado") from None
    except jwt.InvalidTokenError:
        raise UnauthorizedError("Token inválido") from None

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise UnauthorizedError("Token inválido")
    try:
        user_id = UUID(user_id_str)
    except ValueError:
        raise UnauthorizedError("Token inválido") from None

    return auth_service.get_user_by_id(user_id)
