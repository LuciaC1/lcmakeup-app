from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import NotImplementedFeatureError
from app.models.look_product import LookProduct


class LookProductRepository:
    """Repositorio de acceso a datos para la entidad LookProduct."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_look(self, look_id: UUID) -> list[LookProduct]:
        """Lista los productos asociados a un look."""
        # TODO: Implementar consulta de LookProduct ordenada por step_order.
        raise NotImplementedFeatureError(
            "LookProductRepository.list_by_look no implementado todavía"
        )

    def add_product(self, item: LookProduct) -> LookProduct:
        """Asocia un producto a un look."""
        # TODO: Implementar inserción en look_products.
        raise NotImplementedFeatureError(
            "LookProductRepository.add_product no implementado todavía"
        )

    def update_item(self, item: LookProduct) -> LookProduct:
        """Actualiza área, orden o notas de un producto dentro de un look."""
        # TODO: Implementar actualización en look_products.
        raise NotImplementedFeatureError(
            "LookProductRepository.update_item no implementado todavía"
        )

    def remove_product(self, look_id: UUID, product_id: UUID) -> None:
        """Desvincula un producto de un look."""
        # TODO: Implementar borrado por clave compuesta (look_id, product_id).
        raise NotImplementedFeatureError(
            "LookProductRepository.remove_product no implementado todavía"
        )
