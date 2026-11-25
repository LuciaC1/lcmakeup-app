from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LookProductBase(BaseModel):
    """Campos comunes de la relación entre un look y un producto."""

    product_id: UUID
    area: str | None = Field(default=None, max_length=80)
    step_order: int | None = Field(default=None, ge=0)
    notes: str | None = None


class LookProductCreate(LookProductBase):
    """Payload para asociar un producto a un look."""


class LookProductUpdate(BaseModel):
    """Payload para actualizar un paso/producto dentro de un look."""

    area: str | None = Field(default=None, max_length=80)
    step_order: int | None = Field(default=None, ge=0)
    notes: str | None = None


class LookProductResponse(LookProductBase):
    """Representación de un producto dentro de un look."""

    look_id: UUID

    model_config = ConfigDict(from_attributes=True)


class LookBase(BaseModel):
    """Campos comunes de un look de maquillaje."""

    name: str = Field(..., min_length=1, max_length=200)
    occasion: str | None = Field(default=None, max_length=120)
    photo_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None
    is_favorite: bool = False


class LookCreate(LookBase):
    """Payload para crear un look."""


class LookUpdate(BaseModel):
    """Payload para actualizar parcialmente un look."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    occasion: str | None = Field(default=None, max_length=120)
    photo_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None
    is_favorite: bool | None = None


class LookResponse(LookBase):
    """Representación de un look devuelta por la API."""

    id: UUID
    user_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
