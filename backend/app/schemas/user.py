from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserCreate(BaseModel):
    """Payload para registrar un nuevo usuario."""

    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normaliza el email a minúsculas y sin espacios laterales."""
        return v.strip().lower()


class UserLogin(BaseModel):
    """Payload para iniciar sesión."""

    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normaliza el email a minúsculas y sin espacios laterales."""
        return v.strip().lower()


class UserResponse(BaseModel):
    """Representación pública de un usuario (sin password_hash)."""

    id: UUID
    email: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    """Respuesta con el token JWT de acceso."""

    access_token: str
    token_type: str = "bearer"
