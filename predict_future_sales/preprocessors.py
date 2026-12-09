"""Operadores propios para el pipeline de sklearn.

Copia del módulo del repositorio de investigación. El archivo .pkl del
pipeline referencia ``predict_future_sales.preprocessors.Mapper``, así
que este módulo debe existir con el mismo nombre para poder cargarlo.
"""

import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class Mapper(BaseEstimator, TransformerMixin):
    """Reemplaza valores de variables categóricas con un diccionario.

    Los valores que no aparecen en el diccionario quedan como
    faltantes, de modo que un paso posterior de imputación categórica
    los atrapa (por ejemplo, un tipo de producto nuevo que no existía
    en el entrenamiento).

    Args:
        variables: columnas a las que se aplica el mapeo.
        mappings: diccionario {valor original: valor nuevo}.
    """

    def __init__(self, variables: list[str], mappings: dict) -> None:
        if not isinstance(variables, list):
            raise ValueError("variables debe ser una lista")
        if not isinstance(mappings, dict):
            raise ValueError("mappings debe ser un diccionario")
        self.variables = variables
        self.mappings = mappings

    def fit(self, X: pd.DataFrame, y: pd.Series | None = None) -> "Mapper":
        """No aprende nada; solo valida que existan las columnas.

        Args:
            X: datos de entrada.
            y: no se usa.

        Returns:
            El mismo operador.
        """
        faltantes = [var for var in self.variables if var not in X.columns]
        if faltantes:
            raise KeyError(f"Columnas no encontradas: {faltantes}")
        self.feature_names_in_ = list(X.columns)
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Aplica el mapeo a cada variable.

        Args:
            X: datos de entrada.

        Returns:
            Copia del DataFrame con las variables mapeadas.
        """
        X = X.copy()
        for var in self.variables:
            X[var] = X[var].map(self.mappings).astype("object")
        return X

    def get_feature_names_out(self, input_features=None) -> list[str]:
        """Las columnas no cambian de nombre.

        Args:
            input_features: no se usa.

        Returns:
            Nombres de las columnas de entrada.
        """
        return self.feature_names_in_
