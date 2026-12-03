from datetime import date, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import delete as sa_delete
from sqlalchemy import select
from sqlalchemy import update as sa_update
from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    """Repositorio de acceso a datos para la entidad Product."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(
        self,
        user_id: UUID,
        *,
        category: str | None = None,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Product]:
        """Lista productos con filtros opcionales y paginación."""
        stmt = select(Product).where(Product.user_id == user_id)
        if category is not None:
            stmt = stmt.where(Product.category == category)
        if status is not None:
            stmt = stmt.where(Product.status == status)
        stmt = stmt.order_by(Product.created_at.desc()).limit(limit).offset(offset)
        return list(self.db.execute(stmt).scalars().all())

    def list_expiring(self, user_id: UUID, *, days: int = 30) -> list[Product]:
        """Productos cuyo expires_at cae dentro de los próximos N días, orden ascendente."""
        today = date.today()
        deadline = today + timedelta(days=days)
        stmt = (
            select(Product)
            .where(Product.user_id == user_id)
            .where(Product.expires_at.isnot(None))
            .where(Product.expires_at <= deadline)
            .where(Product.expires_at >= today)
            .order_by(Product.expires_at.asc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def get_by_id(self, product_id: UUID, user_id: UUID) -> Product | None:
        """Obtiene un producto por ID verificando pertenencia al usuario."""
        stmt = select(Product).where(Product.id == product_id, Product.user_id == user_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, product: Product) -> Product:
        """Crea un nuevo producto en el inventario."""
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def update(
        self,
        product_id: UUID,
        user_id: UUID,
        values: dict[str, Any],
    ) -> Product | None:
        """Actualiza un producto filtrando explícitamente por id y user_id."""
        if not values:
            return self.get_by_id(product_id, user_id)

        stmt = (
            sa_update(Product)
            .where(Product.id == product_id, Product.user_id == user_id)
            .values(**values)
        )
        result = self.db.execute(stmt)
        self.db.commit()
        if not result.rowcount:
            return None
        # Expirar caché de la sesión para devolver el registro actualizado
        self.db.expire_all()
        return self.get_by_id(product_id, user_id)

    def delete(self, product_id: UUID, user_id: UUID) -> bool:
        """Elimina un producto filtrando explícitamente por id y user_id."""
        stmt = sa_delete(Product).where(Product.id == product_id, Product.user_id == user_id)
        result = self.db.execute(stmt)
        self.db.commit()
        return bool(result.rowcount)
