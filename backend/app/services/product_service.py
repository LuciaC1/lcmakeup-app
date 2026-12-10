from datetime import date
from typing import Any
from uuid import UUID

from dateutil.relativedelta import relativedelta

from app.core.exceptions import NotFoundError, ValidationError
from app.models.enums import ProductStatus
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate


def _calculate_expires_at(opened_at: date | None, pao_months: int | None) -> date | None:
    """Calcula la fecha de vencimiento estimada como opened_at + pao_months meses."""
    if opened_at is not None and pao_months is not None:
        return opened_at + relativedelta(months=pao_months)
    return None


def _validate_status_vs_opened(
    opened_at: date | None,
    status: str | None,
) -> None:
    """Valida que un producto abierto no tenga estado sin_abrir."""
    if opened_at is not None and status == ProductStatus.SIN_ABRIR:
        raise ValidationError("Un producto con fecha de apertura no puede tener estado 'sin_abrir'")


class ProductService:
    """Servicio de negocio para el inventario de productos de maquillaje."""

    def __init__(self, product_repository: ProductRepository) -> None:
        self.product_repository = product_repository

    def _get_owned_product(self, product_id: UUID, user_id: UUID) -> Product:
        """Busca un producto verificando pertenencia; lanza 404 si no es del usuario."""
        product = self.product_repository.get_by_id(product_id, user_id)
        if not product:
            raise NotFoundError("Producto no encontrado")
        return product

    def list_products(
        self,
        user_id: UUID,
        *,
        category: str | None = None,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[ProductResponse]:
        """Lista los productos del usuario con filtros opcionales y paginación."""
        products = self.product_repository.list_by_user(
            user_id, category=category, status=status, limit=limit, offset=offset
        )
        return [ProductResponse.model_validate(p) for p in products]

    def list_expiring(self, user_id: UUID, *, days: int = 30) -> list[ProductResponse]:
        """Lista productos próximos a vencer dentro de los próximos N días."""
        products = self.product_repository.list_expiring(user_id, days=days)
        return [ProductResponse.model_validate(p) for p in products]

    def get_product(self, product_id: UUID, user_id: UUID) -> ProductResponse:
        """Obtiene el detalle de un producto del usuario."""
        product = self._get_owned_product(product_id, user_id)
        return ProductResponse.model_validate(product)

    def create_product(self, user_id: UUID, payload: ProductCreate) -> ProductResponse:
        """Crea un producto, calcula expires_at y valida reglas de negocio."""
        _validate_status_vs_opened(payload.opened_at, payload.status)
        expires_at = _calculate_expires_at(payload.opened_at, payload.pao_months)

        product = Product(
            user_id=user_id,
            name=payload.name,
            brand=payload.brand,
            category=payload.category.value,
            shade=payload.shade,
            finish=payload.finish,
            purchased_at=payload.purchased_at,
            opened_at=payload.opened_at,
            pao_months=payload.pao_months,
            expires_at=expires_at,
            status=payload.status.value,
            notes=payload.notes,
        )
        product = self.product_repository.create(product)
        return ProductResponse.model_validate(product)

    def update_product(
        self,
        product_id: UUID,
        user_id: UUID,
        payload: ProductUpdate,
    ) -> ProductResponse:
        """Actualiza parcialmente un producto y recalcula expires_at."""
        product = self._get_owned_product(product_id, user_id)
        raw_update = payload.model_dump(exclude_unset=True)

        values: dict[str, Any] = {}
        for field, value in raw_update.items():
            if field in ("category", "status") and value is not None:
                values[field] = value.value if hasattr(value, "value") else value
            else:
                values[field] = value

        # Evaluar estado final combinando el producto guardado con los cambios del PATCH
        final_opened_at = values["opened_at"] if "opened_at" in values else product.opened_at
        final_pao_months = values["pao_months"] if "pao_months" in values else product.pao_months
        final_status = values["status"] if "status" in values else product.status

        # Validar coherencia status ↔ opened_at antes de persistir
        _validate_status_vs_opened(final_opened_at, final_status)

        # Recalcular vencimiento con los valores finales
        values["expires_at"] = _calculate_expires_at(final_opened_at, final_pao_months)

        updated = self.product_repository.update(product_id, user_id, values)
        if not updated:
            raise NotFoundError("Producto no encontrado")
        return ProductResponse.model_validate(updated)

    def delete_product(self, product_id: UUID, user_id: UUID) -> str | None:
        """Elimina un producto y devuelve la photo_url para borrado en disco."""
        product = self._get_owned_product(product_id, user_id)
        photo_url = product.photo_url
        deleted = self.product_repository.delete(product_id, user_id)
        if not deleted:
            raise NotFoundError("Producto no encontrado")
        return photo_url

    def set_photo(self, product_id: UUID, user_id: UUID, photo_url: str) -> ProductResponse:
        """Actualiza la URL de la foto de un producto."""
        updated = self.product_repository.update(product_id, user_id, {"photo_url": photo_url})
        if not updated:
            raise NotFoundError("Producto no encontrado")
        return ProductResponse.model_validate(updated)
