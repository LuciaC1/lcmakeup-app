from uuid import UUID

from app.core.exceptions import NotImplementedFeatureError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse


class AuthService:
    """Servicio de autenticación y gestión básica de usuario."""

    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    def register(self, payload: UserCreate) -> UserResponse:
        """Registra un nuevo usuario validando email único y hash de contraseña."""
        # TODO: Verificar email duplicado, hashear contraseña y crear usuario.
        raise NotImplementedFeatureError("AuthService.register no implementado todavía")

    def login(self, payload: UserLogin) -> TokenResponse:
        """Autentica un usuario y devuelve un token JWT."""
        # TODO: Validar credenciales y emitir JWT de acceso.
        raise NotImplementedFeatureError("AuthService.login no implementado todavía")

    def get_profile(self, user: User) -> UserResponse:
        """Devuelve el perfil del usuario autenticado."""
        # TODO: Mapear o enriquecer datos del perfil del usuario.
        raise NotImplementedFeatureError("AuthService.get_profile no implementado todavía")

    def get_user_by_id(self, user_id: UUID) -> User:
        """Obtiene un usuario existente por su ID."""
        # TODO: Consultar usuario y lanzar NotFoundError si no existe.
        raise NotImplementedFeatureError("AuthService.get_user_by_id no implementado todavía")
