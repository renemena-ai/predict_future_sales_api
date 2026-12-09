"""Traducción al español de los errores de validación de Pydantic."""

from typing import Any

MENSAJES: dict[str, str] = {
    "missing": "Falta la columna obligatoria.",
    "float_type": "Se esperaba un número; llegó texto u otro tipo.",
    "int_type": "Se esperaba un número entero.",
    "string_type": "Se esperaba texto o null.",
    "list_type": "El cuerpo debe ser un arreglo JSON de pares.",
    "too_short": "El arreglo debe tener al menos 1 par.",
    "too_long": "El arreglo admite como máximo 1,000 pares.",
    "dict_type": "Cada par debe ser un objeto JSON.",
    "model_attributes_type": "Se esperaba un objeto JSON.",
    "json_invalid": "El cuerpo no es un JSON válido.",
}


def traducir_errores(errores: list[dict[str, Any]]) -> list[dict]:
    """Convierte la lista de errores de Pydantic a mensajes en español.

    Args:
        errores: salida de ``ValidationError.errors()`` o de
            ``RequestValidationError.errors()``.

    Returns:
        Lista de diccionarios con la columna, el mensaje, el tipo de
        error y el valor recibido.
    """
    traducidos = []
    for error in errores:
        tipo = error.get("type")
        ubicacion = [str(p) for p in error.get("loc", ()) if p != "body"]
        if tipo == "json_invalid":
            ubicacion = []
        traducidos.append(
            {
                "columna": ".".join(ubicacion) or "cuerpo",
                "mensaje": MENSAJES.get(tipo, error.get("msg")),
                "tipo": tipo,
                # En una columna faltante Pydantic devuelve toda la fila.
                "valor_recibido": (
                    None if tipo == "missing" else error.get("input")
                ),
            }
        )
    return traducidos


def resumir_errores(errores: list[dict[str, Any]]) -> str:
    """Resume los errores de una fila en un solo texto.

    Args:
        errores: salida de ``ValidationError.errors()``.

    Returns:
        Texto con cada columna y su motivo, separados por punto y coma.
    """
    return "; ".join(
        f"{e['columna']}: {e['mensaje']}" for e in traducir_errores(errores)
    )
