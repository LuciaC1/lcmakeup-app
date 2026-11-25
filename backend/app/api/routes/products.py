from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user, get_product_service
from app.models.user import User
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter()


@router.get("", response_model=list[ProductResponse])
def list_products(
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> list[ProductResponse]:
    """Lista los productos del inventario del usuario."""
    # TODO: Completar listado de productos en ProductService.
    return product_service.list_products(current_user.id)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> ProductResponse:
    """Obtiene el detalle de un producto específico."""
    # TODO: Completar obtención de producto en ProductService.
    return product_service.get_product(product_id, current_user.id)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> ProductResponse:
    """Agrega un nuevo producto al inventario."""
    # TODO: Completar alta de producto en ProductService.
    return product_service.create_product(current_user.id, payload)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: UUID,
    payload: ProductUpdate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> ProductResponse:
    """Actualiza parcialmente un producto del inventario."""
    # TODO: Completar actualización de producto en ProductService.
    return product_service.update_product(product_id, current_user.id, payload)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> None:
    """Elimina un producto del inventario."""
    # TODO: Completar eliminación de producto en ProductService.
    product_service.delete_product(product_id, current_user.id)
