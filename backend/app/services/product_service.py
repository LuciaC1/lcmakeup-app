from uuid import UUID

from app.core.exceptions import NotImplementedFeatureError
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate


class ProductService:
    """Servicio de negocio para el inventario de productos de maquillaje."""

    def __init__(self, product_repository: ProductRepository) -> None:
        self.product_repository = product_repository

    def list_products(self, user_id: UUID) -> list[ProductResponse]:
        """Lista los productos del usuario autenticado."""
        # TODO: Obtener productos del repositorio y transformarlos a ProductResponse.
        raise NotImplementedFeatureError("ProductService.list_products no implementado todavía")

    def get_product(self, product_id: UUID, user_id: UUID) -> ProductResponse:
        """Obtiene el detalle de un producto del usuario."""
        # TODO: Buscar producto y lanzar NotFoundError si no pertenece al usuario.
        raise NotImplementedFeatureError("ProductService.get_product no implementado todavía")

    def create_product(self, user_id: UUID, payload: ProductCreate) -> ProductResponse:
        """Crea un producto y calcula vencimiento estimado si corresponde (PAO)."""
        # TODO: Calcular expires_at a partir de opened_at + pao_months y guardar.
        raise NotImplementedFeatureError("ProductService.create_product no implementado todavía")

    def update_product(
        self,
        product_id: UUID,
        user_id: UUID,
        payload: ProductUpdate,
    ) -> ProductResponse:
        """Actualiza parcialmente un producto existente."""
        # TODO: Validar existencia, aplicar cambios y recalcular vencimiento si aplica.
        raise NotImplementedFeatureError("ProductService.update_product no implementado todavía")

    def delete_product(self, product_id: UUID, user_id: UUID) -> None:
        """Elimina un producto del inventario."""
        # TODO: Verificar propiedad y eliminar mediante el repositorio.
        raise NotImplementedFeatureError("ProductService.delete_product no implementado todavía")
