from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.common import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Endpoint operativo para verificar que la API está en ejecución."""
    settings = get_settings()
    return HealthResponse(status="ok", service=settings.app_name)
