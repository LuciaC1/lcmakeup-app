from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ProductCategory, ProductStatus


class ProductCreate(BaseModel):
    """Payload para crear un producto. expires_at se calcula automáticamente."""

    name: str = Field(..., min_length=1, max_length=200)
    brand: str = Field(..., min_length=1, max_length=150)
    category: ProductCategory
    shade: str | None = Field(default=None, max_length=120)
    finish: str | None = Field(default=None, max_length=80)
    purchased_at: date | None = None
    opened_at: date | None = None
    pao_months: int | None = Field(default=None, ge=0)
    status: ProductStatus = ProductStatus.SIN_ABRIR
    notes: str | None = None


class ProductUpdate(BaseModel):
    """Payload para actualizar parcialmente un producto."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    brand: str | None = Field(default=None, min_length=1, max_length=150)
    category: ProductCategory | None = None
    shade: str | None = Field(default=None, max_length=120)
    finish: str | None = Field(default=None, max_length=80)
    purchased_at: date | None = None
    opened_at: date | None = None
    pao_months: int | None = Field(default=None, ge=0)
    status: ProductStatus | None = None
    notes: str | None = None


class ProductResponse(BaseModel):
    """Representación de un producto devuelta por la API."""

    id: UUID
    user_id: UUID
    name: str
    brand: str
    category: ProductCategory
    shade: str | None
    finish: str | None
    purchased_at: date | None
    opened_at: date | None
    pao_months: int | None
    expires_at: date | None
    status: ProductStatus
    photo_url: str | None
    notes: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
