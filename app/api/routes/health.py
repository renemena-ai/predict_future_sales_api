"""Ruta /health: estado del API y del modelo."""

from datetime import datetime

from fastapi import APIRouter, Request, Response, status

from app.core.config import FORMATO_TIMESTAMP
from app.schemas.prediccion import EstadoSalud

router = APIRouter(tags=["Estado"])


@router.get("/health", response_model=EstadoSalud)
def health(request: Request, response: Response) -> EstadoSalud:
    """Indica que el API está activo y si el modelo se cargó bien.

    Args:
        request: solicitud HTTP; da acceso al servicio de predicción.
        response: respuesta HTTP; cambia a 503 si no hay modelo.

    Returns:
        Estado del API, del modelo y hora de la consulta.
    """
    servicio = request.app.state.servicio
    if not servicio.cargado:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return EstadoSalud(
        estado="ok" if servicio.cargado else "modelo_no_cargado",
        modelo_cargado=servicio.cargado,
        modelo=servicio.ruta_modelo.name,
        timestamp=datetime.now().strftime(FORMATO_TIMESTAMP),
    )
