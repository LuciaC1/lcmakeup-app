from typing import Any

from app.core.exceptions import NotImplementedFeatureError


def hash_password(plain_password: str) -> str:
    """Genera el hash seguro de una contraseña en texto plano."""
    # TODO: Implementar hashing con passlib/bcrypt.
    raise NotImplementedFeatureError("hash_password no implementado todavía")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si una contraseña en texto plano coincide con su hash."""
    # TODO: Implementar verificación con passlib/bcrypt.
    raise NotImplementedFeatureError("verify_password no implementado todavía")


def create_access_token(subject: str, extra_claims: dict[str, Any] | None = None) -> str:
    """Crea un JWT firmado para el usuario autenticado."""
    # TODO: Implementar generación de JWT con PyJWT y Settings.
    raise NotImplementedFeatureError("create_access_token no implementado todavía")


def decode_access_token(token: str) -> dict[str, Any]:
    """Decodifica y valida un token JWT."""
    # TODO: Implementar decodificación y validación de expiración/firma con PyJWT.
    raise NotImplementedFeatureError("decode_access_token no implementado todavía")
