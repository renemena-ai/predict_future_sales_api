"""Contratos de entrada y salida de los endpoints de predicción.

Las columnas de entrada son las mismas que espera el pipeline
completo del proyecto anterior. Todas son obligatorias en el JSON:

- Las que el pipeline imputa aceptan null (rezagos, promedios del mes
  anterior, precio, recencia, tipo de producto y ciudad).
- Las que el pipeline no imputa deben traer un valor.

Las columnas adicionales del JSON se ignoran.
"""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

# Número estricto: acepta enteros y decimales, rechaza texto y booleanos.
NumeroONulo = Annotated[float | None, Field(strict=True)]
Numero = Annotated[float, Field(strict=True)]
Entero = Annotated[int, Field(strict=True)]
TextoONulo = Annotated[str | None, Field(strict=True)]

EJEMPLO_FILA: dict = {
    "shop_id": 5,
    "item_id": 5037,
    "date_block_num": 34,
    "cnt_lag_1": 0.0,
    "cnt_lag_2": 1.0,
    "cnt_lag_3": 3.0,
    "cnt_lag_12": 1.0,
    "item_mean_lag_1": 0.5952,
    "shop_mean_lag_1": 0.1943,
    "cat_mean_lag_1": 0.3956,
    "shop_cat_mean_lag_1": 0.5137,
    "item_price_last": 1499.0,
    "is_new_item": 0,
    "item_age": 14.0,
    "months_since_last_sale": 2.0,
    "month": 11,
    "days_in_month": 30,
    "item_category_id": 19,
    "item_type": "Игры",
    "city": "Вологда",
}


class FilaEntrada(BaseModel):
    """Variables de entrada de un par tienda-producto para un mes."""

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={"examples": [EJEMPLO_FILA]},
    )

    cnt_lag_1: NumeroONulo = Field(
        description="Unidades vendidas del par hace 1 mes."
    )
    cnt_lag_2: NumeroONulo = Field(
        description="Unidades vendidas del par hace 2 meses."
    )
    cnt_lag_3: NumeroONulo = Field(
        description="Unidades vendidas del par hace 3 meses."
    )
    cnt_lag_12: NumeroONulo = Field(
        description="Unidades vendidas del par hace 12 meses."
    )
    item_mean_lag_1: NumeroONulo = Field(
        description="Venta promedio del producto por tienda el mes previo."
    )
    shop_mean_lag_1: NumeroONulo = Field(
        description="Venta promedio por producto de la tienda el mes previo."
    )
    cat_mean_lag_1: NumeroONulo = Field(
        description="Venta promedio de la categoría el mes previo."
    )
    shop_cat_mean_lag_1: NumeroONulo = Field(
        description="Venta promedio de la categoría en la tienda el mes "
        "previo."
    )
    item_price_last: NumeroONulo = Field(
        description="Último precio promedio conocido del producto (rublos)."
    )
    is_new_item: Entero = Field(
        description="1 si el producto no tiene ventas previas, 0 si sí."
    )
    item_age: Numero = Field(
        description="Meses desde la primera venta del producto."
    )
    months_since_last_sale: NumeroONulo = Field(
        description="Meses desde la última venta del par; null si nunca "
        "vendió."
    )
    month: Entero = Field(description="Mes del año que se predice (1-12).")
    days_in_month: Entero = Field(description="Días del mes (28-31).")
    shop_id: Entero = Field(description="Identificador de la tienda.")
    item_category_id: Entero = Field(
        description="Identificador de la categoría del producto."
    )
    item_type: TextoONulo = Field(
        description="Tipo de producto (texto antes de ' - ' en la "
        "categoría, en ruso)."
    )
    city: TextoONulo = Field(
        description="Ciudad de la tienda (en ruso); null si no es física."
    )


class RespuestaPrediccion(BaseModel):
    """Respuesta de /predict_one_row."""

    uuid: str = Field(description="Identificador único de la solicitud.")
    item_cnt_month: float = Field(
        description="Unidades estimadas del par en el mes."
    )
    timestamp: str = Field(
        description="Fecha y hora de la solicitud (YYYY-MM-DD HH:MM:SS)."
    )


class ResultadoFila(BaseModel):
    """Resultado de un par dentro de /predict_multiple_rows."""

    uuid: str = Field(description="Identificador único de la fila.")
    item_cnt_month: float | None = Field(
        description="Unidades estimadas; null si la fila es inválida."
    )
    timestamp: str = Field(
        description="Fecha y hora del lote (YYYY-MM-DD HH:MM:SS)."
    )
    error: str | None = Field(
        description="Motivo del fallo de la fila; null si se predijo."
    )


class EstadoSalud(BaseModel):
    """Respuesta de /health."""

    estado: str = Field(description="'ok' si el API está activo.")
    modelo_cargado: bool = Field(
        description="True si el pipeline se cargó correctamente."
    )
    modelo: str = Field(description="Archivo del pipeline cargado.")
    timestamp: str = Field(description="Fecha y hora de la consulta.")
