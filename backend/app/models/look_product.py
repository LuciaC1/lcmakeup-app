from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.look import Look
    from app.models.product import Product


class LookProduct(Base):
    """Tabla intermedia que asocia productos y pasos dentro de un look."""

    __tablename__ = "look_products"

    look_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("looks.id", ondelete="CASCADE"),
        primary_key=True,
    )
    product_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        primary_key=True,
    )
    area: Mapped[str | None] = mapped_column(String(80), nullable=True)
    step_order: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    look: Mapped["Look"] = relationship(back_populates="product_associations")
    product: Mapped["Product"] = relationship(back_populates="look_associations")
