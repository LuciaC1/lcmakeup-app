from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

# bcrypt solo procesa los primeros 72 bytes en UTF-8
BCRYPT_MAX_PASSWORD_BYTES = 72


def _validate_password_max_bytes(password: str) -> str:
    """Valida que la contraseña no exceda el límite de 72 bytes de bcrypt."""
    if len(password.encode("utf-8")) > BCRYPT_MAX_PASSWORD_BYTES:
        raise ValueError(f"La contraseña no puede superar {BCRYPT_MAX_PASSWORD_BYTES} bytes")
    return password


class UserCreate(BaseModel):
    """Payload para registrar un nuevo usuario."""

    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8, max_length=BCRYPT_MAX_PASSWORD_BYTES)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normaliza el email a minúsculas y sin espacios laterales."""
        return v.strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, v: str) -> str:
        """Valida límite de 72 bytes UTF-8 para bcrypt."""
        return _validate_password_max_bytes(v)


class UserLogin(BaseModel):
    """Payload para iniciar sesión."""

    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=BCRYPT_MAX_PASSWORD_BYTES)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normaliza el email a minúsculas y sin espacios laterales."""
        return v.strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, v: str) -> str:
        """Valida límite de 72 bytes UTF-8 para bcrypt."""
        return _validate_password_max_bytes(v)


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
