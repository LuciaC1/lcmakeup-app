from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Respuesta del endpoint de salud del servicio."""

    status: str
    service: str


class MessageResponse(BaseModel):
    """Respuesta genérica con un mensaje informativo."""

    message: str
