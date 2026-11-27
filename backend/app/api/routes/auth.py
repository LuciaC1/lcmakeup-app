from fastapi import APIRouter, Depends, status

from app.api.deps import get_auth_service, get_current_user
from app.models.user import User
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: UserCreate,
    auth_service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> UserResponse:
    """Registra una nueva cuenta de usuario."""
    return auth_service.register(payload)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> TokenResponse:
    """Inicia sesión y devuelve un token JWT."""
    return auth_service.login(payload)


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),  # noqa: B008
    auth_service: AuthService = Depends(get_auth_service),  # noqa: B008
) -> UserResponse:
    """Devuelve el perfil del usuario autenticado."""
    return auth_service.get_profile(current_user)
