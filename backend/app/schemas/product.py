from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    """Campos comunes de un producto de maquillaje."""

    name: str = Field(..., min_length=1, max_length=200)
    brand: str = Field(..., min_length=1, max_length=150)
    category: str = Field(..., min_length=1, max_length=100)
    shade: str | None = Field(default=None, max_length=120)
    finish: str | None = Field(default=None, max_length=80)
    purchased_at: date | None = None
    opened_at: date | None = None
    pao_months: int | None = Field(default=None, ge=0)
    expires_at: date | None = None
    status: str = Field(default="active", max_length=50)
    photo_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None


class ProductCreate(ProductBase):
    """Payload para crear un producto."""


class ProductUpdate(BaseModel):
    """Payload para actualizar parcialmente un producto."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    brand: str | None = Field(default=None, min_length=1, max_length=150)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    shade: str | None = Field(default=None, max_length=120)
    finish: str | None = Field(default=None, max_length=80)
    purchased_at: date | None = None
    opened_at: date | None = None
    pao_months: int | None = Field(default=None, ge=0)
    expires_at: date | None = None
    status: str | None = Field(default=None, max_length=50)
    photo_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None


class ProductResponse(ProductBase):
    """Representación de un producto devuelta por la API."""

    id: UUID
    user_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
