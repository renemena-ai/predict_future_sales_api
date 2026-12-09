"""Ruta /predict_one_row: predicción de un par tienda-producto."""

from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, status

from app.core.config import FORMATO_TIMESTAMP
from app.core.logging import logger
from app.schemas.prediccion import FilaEntrada, RespuestaPrediccion
from app.services.predictor import es_valida, fuera_de_rango

router = APIRouter(tags=["Predicción"])


@router.post("/predict_one_row", response_model=RespuestaPrediccion)
def predict_one_row(
    fila: FilaEntrada, request: Request
) -> RespuestaPrediccion:
    """Predice las ventas mensuales de un par tienda-producto.

    Args:
        fila: variables de entrada del par, con las columnas del
            pipeline (las que se pueden imputar aceptan null).
        request: solicitud HTTP; da acceso al servicio de predicción.

    Returns:
        UUID de la solicitud, unidades estimadas y fecha y hora.

    Raises:
        HTTPException: 500 si el modelo genera un valor no numérico o
            infinito.
    """
    id_solicitud = str(uuid4())
    marca = datetime.now().strftime(FORMATO_TIMESTAMP)
    servicio = request.app.state.servicio
    datos = fila.model_dump()

    logger.info(
        "uuid=%s | /predict_one_row | shop_id=%s item_category_id=%s",
        id_solicitud,
        datos["shop_id"],
        datos["item_category_id"],
    )
    for aviso in servicio.advertencias(datos):
        logger.warning("uuid=%s | %s", id_solicitud, aviso)

    prediccion = float(servicio.predecir([datos])[0])
    if not es_valida(prediccion):
        logger.error(
            "uuid=%s | el modelo generó un valor no válido: %s",
            id_solicitud,
            prediccion,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="El modelo generó un valor no numérico o infinito.",
        )
    if fuera_de_rango(prediccion):
        logger.warning(
            "uuid=%s | predicción %.4f fuera del rango esperado [0, 20]",
            id_solicitud,
            prediccion,
        )

    logger.info(
        "uuid=%s | item_cnt_month=%.4f", id_solicitud, prediccion
    )
    return RespuestaPrediccion(
        uuid=id_solicitud,
        item_cnt_month=round(prediccion, 4),
        timestamp=marca,
    )
