from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import NotImplementedFeatureError
from app.models.product import Product


class ProductRepository:
    """Repositorio de acceso a datos para la entidad Product."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(self, user_id: UUID) -> list[Product]:
        """Lista los productos pertenecientes a un usuario."""
        # TODO: Implementar consulta filtrada por user_id.
        raise NotImplementedFeatureError("ProductRepository.list_by_user no implementado todavía")

    def get_by_id(self, product_id: UUID, user_id: UUID) -> Product | None:
        """Obtiene un producto por ID verificando pertenencia al usuario."""
        # TODO: Implementar consulta de producto por ID y user_id.
        raise NotImplementedFeatureError("ProductRepository.get_by_id no implementado todavía")

    def create(self, product: Product) -> Product:
        """Crea un nuevo producto en el inventario."""
        # TODO: Implementar inserción de producto.
        raise NotImplementedFeatureError("ProductRepository.create no implementado todavía")

    def update(self, product: Product) -> Product:
        """Actualiza un producto existente."""
        # TODO: Implementar actualización de producto.
        raise NotImplementedFeatureError("ProductRepository.update no implementado todavía")

    def delete(self, product: Product) -> None:
        """Elimina un producto del inventario."""
        # TODO: Implementar borrado de producto.
        raise NotImplementedFeatureError("ProductRepository.delete no implementado todavía")
