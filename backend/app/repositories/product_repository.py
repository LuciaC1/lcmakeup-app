from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import select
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

    def update(self, product: Product) -> Product:
        """Persiste los cambios de un producto existente."""
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        """Elimina un producto del inventario."""
        self.db.delete(product)
        self.db.commit()
