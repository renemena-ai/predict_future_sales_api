"""Configuración del API: rutas, columnas del modelo y valores de
referencia del entrenamiento.

Los rangos y categorías conocidas salen de la tabla de modelado del
proyecto de investigación (meses 0 a 33). El API no rechaza valores
fuera de ellos: solo los usa para escribir advertencias en el log.
"""

from pathlib import Path

RAIZ: Path = Path(__file__).resolve().parents[2]
RUTA_MODELO: Path = RAIZ / "models" / "full_pipeline.pkl"
RUTA_LOGS: Path = RAIZ / "logs" / "api.log"

TITULO: str = "API de predicción - Predict Future Sales"
DESCRIPCION: str = (
    "Expone el pipeline completo (ingeniería de características + "
    "Random Forest) para estimar las ventas mensuales "
    "(item_cnt_month) de un par tienda-producto."
)
VERSION: str = "1.0.0"

FORMATO_TIMESTAMP: str = "%Y-%m-%d %H:%M:%S"
MAX_FILAS_LOTE: int = 1_000

# Rango del objetivo con el que se entrenó y evalúa el modelo.
RANGO_PREDICCION: tuple[float, float] = (0.0, 20.0)

# Columnas que espera el pipeline, en el orden del entrenamiento.
COLUMNAS_MODELO: list[str] = [
    "cnt_lag_1",
    "cnt_lag_2",
    "cnt_lag_3",
    "cnt_lag_12",
    "item_mean_lag_1",
    "shop_mean_lag_1",
    "cat_mean_lag_1",
    "shop_cat_mean_lag_1",
    "item_price_last",
    "is_new_item",
    "item_age",
    "months_since_last_sale",
    "month",
    "days_in_month",
    "shop_id",
    "item_category_id",
    "item_type",
    "city",
]

# Rango observado (mínimo, máximo) de cada columna numérica en el
# entrenamiento. item_age y months_since_last_sale llegan a 34 al
# predecir noviembre 2015. Un valor fuera de rango solo genera una
# advertencia.
RANGOS_OBSERVADOS: dict[str, tuple[float, float]] = {
    "cnt_lag_1": (-22.0, 1305.0),
    "cnt_lag_2": (-22.0, 1305.0),
    "cnt_lag_3": (-4.0, 1305.0),
    "cnt_lag_12": (-4.0, 1305.0),
    "item_mean_lag_1": (-0.59, 267.87),
    "shop_mean_lag_1": (0.0, 2.21),
    "cat_mean_lag_1": (0.0, 267.87),
    "shop_cat_mean_lag_1": (-1.0, 1305.0),
    "item_price_last": (0.1, 36990.0),
    "is_new_item": (0.0, 1.0),
    "item_age": (0.0, 34.0),
    "months_since_last_sale": (1.0, 34.0),
    "month": (1.0, 12.0),
    "days_in_month": (28.0, 31.0),
    "shop_id": (2.0, 59.0),
    "item_category_id": (0.0, 83.0),
}

# Tipos de producto (texto antes de " - " en la categoría) que conoce
# el Mapper del pipeline.
TIPOS_CONOCIDOS: frozenset[str] = frozenset(
    {
        "PC",
        "Аксессуары",
        "Билеты (Цифра)",
        "Доставка товара",
        "Игровые консоли",
        "Игры",
        "Игры Android",
        "Игры MAC",
        "Игры PC",
        "Карты оплаты",
        "Карты оплаты (Кино, Музыка, Игры)",
        "Кино",
        "Книги",
        "Музыка",
        "Подарки",
        "Программы",
        "Служебные",
        "Чистые носители (шпиль)",
        "Чистые носители (штучные)",
        "Элементы питания",
    }
)

# Ciudades de las tiendas vistas en el entrenamiento.
CIUDADES_CONOCIDAS: frozenset[str] = frozenset(
    {
        "Адыгея",
        "Балашиха",
        "Волжский",
        "Вологда",
        "Воронеж",
        "Жуковский",
        "Казань",
        "Калуга",
        "Коломна",
        "Красноярск",
        "Курск",
        "Москва",
        "Н.Новгород",
        "Новосибирск",
        "Омск",
        "РостовНаДону",
        "СПб",
        "Самара",
        "Сергиев",
        "Сургут",
        "Томск",
        "Тюмень",
        "Уфа",
        "Чехов",
        "Якутск",
        "Ярославль",
    }
)
