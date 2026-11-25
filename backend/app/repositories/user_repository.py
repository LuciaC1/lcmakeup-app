from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import NotImplementedFeatureError
from app.models.user import User


class UserRepository:
    """Repositorio de acceso a datos para la entidad User."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: UUID) -> User | None:
        """Busca un usuario por su UUID."""
        # TODO: Implementar consulta de usuario por ID.
        raise NotImplementedFeatureError("UserRepository.get_by_id no implementado todavía")

    def get_by_email(self, email: str) -> User | None:
        """Busca un usuario por email."""
        # TODO: Implementar consulta de usuario por email.
        raise NotImplementedFeatureError("UserRepository.get_by_email no implementado todavía")

    def create(self, email: str, password_hash: str) -> User:
        """Persiste un nuevo usuario en la base de datos."""
        # TODO: Implementar inserción de usuario.
        raise NotImplementedFeatureError("UserRepository.create no implementado todavía")
