from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import NotImplementedFeatureError
from app.models.look import Look


class LookRepository:
    """Repositorio de acceso a datos para la entidad Look."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(self, user_id: UUID) -> list[Look]:
        """Lista los looks guardados de un usuario."""
        # TODO: Implementar consulta de looks filtrada por user_id.
        raise NotImplementedFeatureError("LookRepository.list_by_user no implementado todavía")

    def get_by_id(self, look_id: UUID, user_id: UUID) -> Look | None:
        """Obtiene un look por ID verificando pertenencia al usuario."""
        # TODO: Implementar consulta de look por ID y user_id.
        raise NotImplementedFeatureError("LookRepository.get_by_id no implementado todavía")

    def create(self, look: Look) -> Look:
        """Guarda un nuevo look."""
        # TODO: Implementar inserción de look.
        raise NotImplementedFeatureError("LookRepository.create no implementado todavía")

    def update(self, look: Look) -> Look:
        """Actualiza un look existente."""
        # TODO: Implementar actualización de look.
        raise NotImplementedFeatureError("LookRepository.update no implementado todavía")

    def delete(self, look: Look) -> None:
        """Elimina un look."""
        # TODO: Implementar borrado de look.
        raise NotImplementedFeatureError("LookRepository.delete no implementado todavía")
