from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user, get_look_service
from app.models.user import User
from app.schemas.look import (
    LookCreate,
    LookProductCreate,
    LookProductResponse,
    LookProductUpdate,
    LookResponse,
    LookUpdate,
)
from app.services.look_service import LookService

router = APIRouter()


@router.get("", response_model=list[LookResponse])
def list_looks(
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> list[LookResponse]:
    """Lista los looks guardados del usuario."""
    # TODO: Completar listado de looks en LookService.
    return look_service.list_looks(current_user.id)


@router.get("/{look_id}", response_model=LookResponse)
def get_look(
    look_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> LookResponse:
    """Obtiene el detalle de un look."""
    # TODO: Completar obtención de look en LookService.
    return look_service.get_look(look_id, current_user.id)


@router.post("", response_model=LookResponse, status_code=status.HTTP_201_CREATED)
def create_look(
    payload: LookCreate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> LookResponse:
    """Crea un nuevo look."""
    # TODO: Completar creación de look en LookService.
    return look_service.create_look(current_user.id, payload)


@router.patch("/{look_id}", response_model=LookResponse)
def update_look(
    look_id: UUID,
    payload: LookUpdate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> LookResponse:
    """Actualiza parcialmente un look."""
    # TODO: Completar actualización de look en LookService.
    return look_service.update_look(look_id, current_user.id, payload)


@router.delete("/{look_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_look(
    look_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> None:
    """Elimina un look guardado."""
    # TODO: Completar eliminación de look en LookService.
    look_service.delete_look(look_id, current_user.id)


@router.get("/{look_id}/products", response_model=list[LookProductResponse])
def list_look_products(
    look_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> list[LookProductResponse]:
    """Lista los productos asociados a un look."""
    # TODO: Completar listado de productos del look en LookService.
    return look_service.list_look_products(look_id, current_user.id)


@router.post(
    "/{look_id}/products",
    response_model=LookProductResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_product_to_look(
    look_id: UUID,
    payload: LookProductCreate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> LookProductResponse:
    """Asocia un producto a un look."""
    # TODO: Completar asociación de producto al look en LookService.
    return look_service.add_product_to_look(look_id, current_user.id, payload)


@router.patch("/{look_id}/products/{product_id}", response_model=LookProductResponse)
def update_look_product(
    look_id: UUID,
    product_id: UUID,
    payload: LookProductUpdate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> LookProductResponse:
    """Actualiza un producto dentro de un look."""
    # TODO: Completar actualización de LookProduct en LookService.
    return look_service.update_look_product(look_id, product_id, current_user.id, payload)


@router.delete("/{look_id}/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_product_from_look(
    look_id: UUID,
    product_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    look_service: LookService = Depends(get_look_service),  # noqa: B008
) -> None:
    """Quita un producto de un look."""
    # TODO: Completar desvinculación de producto del look en LookService.
    look_service.remove_product_from_look(look_id, product_id, current_user.id)
