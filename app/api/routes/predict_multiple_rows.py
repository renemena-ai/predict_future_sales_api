"""Ruta /predict_multiple_rows: predicción de 1 a 1,000 pares."""

from datetime import datetime
from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, Body, Request
from pydantic import ValidationError

from app.core.config import FORMATO_TIMESTAMP, MAX_FILAS_LOTE
from app.core.errores import resumir_errores
from app.core.logging import logger
from app.schemas.prediccion import EJEMPLO_FILA, FilaEntrada, ResultadoFila
from app.services.predictor import es_valida, fuera_de_rango

router = APIRouter(tags=["Predicción"])

CuerpoLote = Annotated[
    list[Any],
    Body(
        min_length=1,
        max_length=MAX_FILAS_LOTE,
        description="Arreglo JSON (sin llave contenedora) de 1 a 1,000 "
        "pares; cada par usa el formato de /predict_one_row.",
        examples=[[EJEMPLO_FILA, {**EJEMPLO_FILA, "cnt_lag_3": None}]],
    ),
]


@router.post(
    "/predict_multiple_rows", response_model=list[ResultadoFila]
)
def predict_multiple_rows(
    filas: CuerpoLote, request: Request
) -> list[ResultadoFila]:
    """Predice las ventas mensuales de varios pares tienda-producto.

    Una fila inválida no detiene el lote: esa fila devuelve
    ``item_cnt_month`` en null y el motivo en ``error``. Todas las filas
    comparten el mismo timestamp.

    Args:
        filas: arreglo de 1 a 1,000 objetos con las columnas del
            pipeline.
        request: solicitud HTTP; da acceso al servicio de predicción.

    Returns:
        Un resultado por par, en el mismo orden de la entrada.
    """
    marca = datetime.now().strftime(FORMATO_TIMESTAMP)
    servicio = request.app.state.servicio
    ids = [str(uuid4()) for _ in filas]
    errores: list[str | None] = [None] * len(filas)
    validas: dict[int, dict] = {}

    logger.info(
        "uuid_lote=%s | /predict_multiple_rows | %d pares",
        ids[0],
        len(filas),
    )
    for posicion, fila in enumerate(filas):
        if not isinstance(fila, dict):
            errores[posicion] = "El par debe ser un objeto JSON."
            continue
        try:
            datos = FilaEntrada.model_validate(fila).model_dump()
        except ValidationError as error:
            errores[posicion] = resumir_errores(error.errors())
            continue
        validas[posicion] = datos
        for aviso in servicio.advertencias(datos):
            logger.warning("uuid=%s | %s", ids[posicion], aviso)

    predicciones: dict[int, float] = {}
    if validas:
        valores = servicio.predecir(list(validas.values()))
        for posicion, valor in zip(validas, valores):
            valor = float(valor)
            if not es_valida(valor):
                errores[posicion] = (
                    "El modelo generó un valor no numérico o infinito."
                )
                continue
            if fuera_de_rango(valor):
                logger.warning(
                    "uuid=%s | predicción %.4f fuera del rango esperado "
                    "[0, 20]",
                    ids[posicion],
                    valor,
                )
            predicciones[posicion] = round(valor, 4)

    resultados = []
    for posicion, id_fila in enumerate(ids):
        if errores[posicion] is not None:
            logger.warning(
                "uuid=%s | par %d inválido: %s",
                id_fila,
                posicion + 1,
                errores[posicion],
            )
        else:
            logger.info(
                "uuid=%s | par %d item_cnt_month=%.4f",
                id_fila,
                posicion + 1,
                predicciones[posicion],
            )
        resultados.append(
            ResultadoFila(
                uuid=id_fila,
                item_cnt_month=predicciones.get(posicion),
                timestamp=marca,
                error=errores[posicion],
            )
        )
    return resultados
