from uuid import UUID

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse


class AuthService:
    """Servicio de autenticación y gestión básica de usuario."""

    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    def register(self, payload: UserCreate) -> UserResponse:
        """Registra un nuevo usuario validando email único y hash de contraseña."""
        existing = self.user_repository.get_by_email(payload.email)
        if existing:
            raise ConflictError("El email ya está registrado")
        hashed = hash_password(payload.password)
        user = self.user_repository.create(payload.email, hashed)
        return UserResponse.model_validate(user)

    def login(self, payload: UserLogin) -> TokenResponse:
        """Autentica un usuario y devuelve un token JWT de acceso."""
        # Mensaje genérico para no revelar si el email existe
        user = self.user_repository.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedError("Credenciales inválidas")
        token = create_access_token(str(user.id))
        return TokenResponse(access_token=token)

    def get_profile(self, user: User) -> UserResponse:
        """Devuelve el perfil del usuario autenticado."""
        return UserResponse.model_validate(user)

    def get_user_by_id(self, user_id: UUID) -> User:
        """Obtiene un usuario existente por su ID."""
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise UnauthorizedError("Usuario no encontrado")
        return user
