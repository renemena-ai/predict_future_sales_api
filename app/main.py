"""Punto de entrada del API: crea la aplicación y registra las rutas.

Levantar con:
    uvicorn app.main:app --reload
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes import health, predict_multiple_rows, predict_one_row
from app.core.config import DESCRIPCION, RUTA_MODELO, TITULO, VERSION
from app.core.errores import traducir_errores
from app.core.logging import logger
from app.services.predictor import ServicioPrediccion


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
    """Carga el pipeline una sola vez al iniciar el API.

    Args:
        app: aplicación de FastAPI.

    Yields:
        Control a la aplicación mientras está en ejecución.
    """
    servicio = ServicioPrediccion(RUTA_MODELO)
    try:
        servicio.cargar()
        logger.info("Modelo cargado: %s", RUTA_MODELO.name)
    except Exception as error:  # el API arranca y /health lo reporta
        logger.error("No se pudo cargar el modelo: %s", error)
    app.state.servicio = servicio
    yield
    logger.info("API detenido")


app = FastAPI(
    title=TITULO,
    description=DESCRIPCION,
    version=VERSION,
    lifespan=ciclo_de_vida,
)
app.include_router(health.router)
app.include_router(predict_one_row.router)
app.include_router(predict_multiple_rows.router)


@app.exception_handler(RequestValidationError)
async def error_de_validacion(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """Responde 422 con la causa en español y deja registro en el log.

    Args:
        request: solicitud HTTP rechazada.
        error: errores de validación de Pydantic.

    Returns:
        Respuesta 422 con la llave ``detail``.
    """
    detalle = traducir_errores(error.errors())
    logger.warning(
        "%s | 422 | %s",
        request.url.path,
        "; ".join(f"{d['columna']}: {d['mensaje']}" for d in detalle),
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": detalle},
    )
