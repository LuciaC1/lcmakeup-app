from uuid import UUID

from fastapi import APIRouter, Depends, Query, UploadFile, status

from app.api.deps import get_current_user, get_product_service, get_storage_service
from app.models.enums import ProductCategory, ProductStatus
from app.models.user import User
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.services.product_service import ProductService
from app.services.storage_service import StorageService

router = APIRouter()


@router.get("/expiring", response_model=list[ProductResponse])
def list_expiring_products(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> list[ProductResponse]:
    """Lista productos cuyo vencimiento cae dentro de los próximos N días."""
    return product_service.list_expiring(current_user.id, days=days)


@router.get("", response_model=list[ProductResponse])
def list_products(
    category: ProductCategory | None = None,
    product_status: ProductStatus | None = Query(default=None, alias="status"),  # noqa: B008
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> list[ProductResponse]:
    """Lista los productos del inventario del usuario con filtros y paginación."""
    return product_service.list_products(
        current_user.id,
        category=category.value if category else None,
        status=product_status.value if product_status else None,
        limit=limit,
        offset=offset,
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> ProductResponse:
    """Obtiene el detalle de un producto específico."""
    return product_service.get_product(product_id, current_user.id)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> ProductResponse:
    """Agrega un nuevo producto al inventario."""
    return product_service.create_product(current_user.id, payload)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: UUID,
    payload: ProductUpdate,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
) -> ProductResponse:
    """Actualiza parcialmente un producto del inventario."""
    return product_service.update_product(product_id, current_user.id, payload)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: UUID,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
    storage: StorageService = Depends(get_storage_service),  # noqa: B008
) -> None:
    """Elimina un producto del inventario y su foto del disco si tiene."""
    photo_url = product_service.delete_product(product_id, current_user.id)
    if photo_url:
        storage.delete_image(photo_url)


@router.post("/{product_id}/photo", response_model=ProductResponse)
async def upload_product_photo(
    product_id: UUID,
    file: UploadFile,
    current_user: User = Depends(get_current_user),  # noqa: B008
    product_service: ProductService = Depends(get_product_service),  # noqa: B008
    storage: StorageService = Depends(get_storage_service),  # noqa: B008
) -> ProductResponse:
    """Sube o reemplaza la foto de un producto."""
    # Verificar que el producto existe y obtener foto anterior
    existing = product_service.get_product(product_id, current_user.id)
    old_photo_url = existing.photo_url

    # Guardar la nueva foto (valida tipo y tamaño internamente)
    new_photo_url = await storage.save_image(file, subdir="products")

    try:
        result = product_service.set_photo(product_id, current_user.id, new_photo_url)
    except Exception:
        # Si falla la actualización en DB, eliminar la foto recién subida
        storage.delete_image(new_photo_url)
        raise

    # Eliminar la foto anterior del disco
    if old_photo_url:
        storage.delete_image(old_photo_url)

    return result
