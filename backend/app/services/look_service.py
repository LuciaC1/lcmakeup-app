from uuid import UUID

from app.core.exceptions import NotImplementedFeatureError
from app.repositories.look_product_repository import LookProductRepository
from app.repositories.look_repository import LookRepository
from app.schemas.look import (
    LookCreate,
    LookProductCreate,
    LookProductResponse,
    LookProductUpdate,
    LookResponse,
    LookUpdate,
)


class LookService:
    """Servicio de negocio para looks guardados y sus productos asociados."""

    def __init__(
        self,
        look_repository: LookRepository,
        look_product_repository: LookProductRepository,
    ) -> None:
        self.look_repository = look_repository
        self.look_product_repository = look_product_repository

    def list_looks(self, user_id: UUID) -> list[LookResponse]:
        """Lista los looks guardados por el usuario."""
        # TODO: Consultar looks del usuario en el repositorio.
        raise NotImplementedFeatureError("LookService.list_looks no implementado todavía")

    def get_look(self, look_id: UUID, user_id: UUID) -> LookResponse:
        """Obtiene el detalle de un look."""
        # TODO: Buscar look y lanzar NotFoundError si no existe.
        raise NotImplementedFeatureError("LookService.get_look no implementado todavía")

    def create_look(self, user_id: UUID, payload: LookCreate) -> LookResponse:
        """Crea un nuevo look para el usuario."""
        # TODO: Persistir el look mediante LookRepository.
        raise NotImplementedFeatureError("LookService.create_look no implementado todavía")

    def update_look(
        self,
        look_id: UUID,
        user_id: UUID,
        payload: LookUpdate,
    ) -> LookResponse:
        """Actualiza un look existente."""
        # TODO: Validar propiedad y actualizar look.
        raise NotImplementedFeatureError("LookService.update_look no implementado todavía")

    def delete_look(self, look_id: UUID, user_id: UUID) -> None:
        """Elimina un look guardado."""
        # TODO: Validar propiedad y eliminar look.
        raise NotImplementedFeatureError("LookService.delete_look no implementado todavía")

    def list_look_products(self, look_id: UUID, user_id: UUID) -> list[LookProductResponse]:
        """Lista los productos incluidos en un look."""
        # TODO: Validar acceso al look y listar look_products.
        raise NotImplementedFeatureError("LookService.list_look_products no implementado todavía")

    def add_product_to_look(
        self,
        look_id: UUID,
        user_id: UUID,
        payload: LookProductCreate,
    ) -> LookProductResponse:
        """Agrega un producto del usuario a un look."""
        # TODO: Validar que look y product pertenezcan al usuario y asociarlos.
        raise NotImplementedFeatureError("LookService.add_product_to_look no implementado todavía")

    def update_look_product(
        self,
        look_id: UUID,
        product_id: UUID,
        user_id: UUID,
        payload: LookProductUpdate,
    ) -> LookProductResponse:
        """Actualiza área, orden o notas de un producto dentro de un look."""
        # TODO: Validar propiedad y actualizar registro en look_products.
        raise NotImplementedFeatureError("LookService.update_look_product no implementado todavía")

    def remove_product_from_look(
        self,
        look_id: UUID,
        product_id: UUID,
        user_id: UUID,
    ) -> None:
        """Quita un producto de un look."""
        # TODO: Validar propiedad y eliminar asociación en look_products.
        raise NotImplementedFeatureError(
            "LookService.remove_product_from_look no implementado todavía"
        )
