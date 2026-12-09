"""Carga del pipeline completo y lógica de predicción."""

import math
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.core.config import (
    CIUDADES_CONOCIDAS,
    COLUMNAS_MODELO,
    RAIZ,
    RANGO_PREDICCION,
    RANGOS_OBSERVADOS,
    TIPOS_CONOCIDOS,
)

COLUMNAS_TEXTO: list[str] = ["item_type", "city"]

# El .pkl contiene el operador Mapper del paquete predict_future_sales,
# que se incluye en la raíz de este repositorio.
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


class ErrorPrediccion(Exception):
    """El modelo devolvió un valor no numérico o infinito."""


class ServicioPrediccion:
    """Mantiene el pipeline en memoria y genera predicciones.

    Args:
        ruta_modelo: ruta del archivo .pkl del pipeline completo.
    """

    def __init__(self, ruta_modelo: Path) -> None:
        self.ruta_modelo = ruta_modelo
        self.pipeline = None
        self.tiendas_conocidas: set[int] = set()
        self.categorias_conocidas: set[int] = set()

    @property
    def cargado(self) -> bool:
        """Indica si el pipeline ya está en memoria."""
        return self.pipeline is not None

    def cargar(self) -> None:
        """Carga el pipeline desde disco y lee los IDs que conoce."""
        self.pipeline = joblib.load(self.ruta_modelo)
        codificador = self.pipeline.named_steps["codificar_media"]
        self.tiendas_conocidas = {
            int(k) for k in codificador.encoder_dict_["shop_id"]
        }
        self.categorias_conocidas = {
            int(k) for k in codificador.encoder_dict_["item_category_id"]
        }

    def advertencias(self, fila: dict) -> list[str]:
        """Revisa una fila y lista lo que conviene dejar en el log.

        No modifica la fila ni la rechaza: el pipeline la procesa igual.

        Args:
            fila: variables de entrada ya validadas.

        Returns:
            Lista de advertencias en texto.
        """
        avisos = []
        if fila["shop_id"] not in self.tiendas_conocidas:
            avisos.append(
                f"shop_id={fila['shop_id']} no visto en el entrenamiento; "
                "se codifica con la media global"
            )
        if fila["item_category_id"] not in self.categorias_conocidas:
            avisos.append(
                f"item_category_id={fila['item_category_id']} no visto en "
                "el entrenamiento; se codifica con la media global"
            )
        tipo = fila["item_type"]
        if tipo is not None and tipo not in TIPOS_CONOCIDOS:
            avisos.append(
                f"item_type='{tipo}' no visto en el entrenamiento; "
                "se imputa como 'Missing'"
            )
        ciudad = fila["city"]
        if ciudad is not None and ciudad not in CIUDADES_CONOCIDAS:
            avisos.append(
                f"city='{ciudad}' no vista en el entrenamiento; "
                "se agrupa como 'Rare'"
            )

        nulos = [c for c in COLUMNAS_MODELO if fila[c] is None]
        if nulos:
            avisos.append("valores imputados por el pipeline: " + ", ".join(
                nulos
            ))

        for columna, (minimo, maximo) in RANGOS_OBSERVADOS.items():
            valor = fila[columna]
            if valor is not None and not minimo <= valor <= maximo:
                avisos.append(
                    f"{columna}={valor} fuera del rango observado "
                    f"[{minimo}, {maximo}]"
                )
        return avisos

    def predecir(self, filas: list[dict]) -> np.ndarray:
        """Aplica el pipeline completo a una o varias filas.

        Args:
            filas: variables de entrada ya validadas.

        Returns:
            Arreglo con la predicción de cada fila, en el mismo orden.
        """
        datos = pd.DataFrame(filas, columns=COLUMNAS_MODELO)
        numericas = [c for c in COLUMNAS_MODELO if c not in COLUMNAS_TEXTO]
        datos[numericas] = datos[numericas].astype("float64")
        datos[COLUMNAS_TEXTO] = datos[COLUMNAS_TEXTO].astype("object")
        return np.asarray(self.pipeline.predict(datos), dtype="float64")


def es_valida(prediccion: float) -> bool:
    """Indica si una predicción es un número finito."""
    return isinstance(prediccion, float) and math.isfinite(prediccion)


def fuera_de_rango(prediccion: float) -> bool:
    """Indica si la predicción sale del rango con que se entrenó."""
    minimo, maximo = RANGO_PREDICCION
    return not minimo <= prediccion <= maximo
