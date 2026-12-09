# API de predicción · Predict Future Sales

API de FastAPI que expone el **pipeline completo** del proyecto de investigación ([predict-future-sales](https://github.com/Santacruz97/predict-future-sales)): los 14 pasos de ingeniería de características y el modelo ganador (Random Forest, RMSE de validación 0.7958). Estima las ventas mensuales (`item_cnt_month`) de un par tienda-producto.

El pipeline se carga **una sola vez** al iniciar el API. La web app ([predict_future_sales_webapp](https://github.com/renemena-ai/predict_future_sales_webapp)) lo consume por HTTP.

## Estructura

```
predict_future_sales_api/
├── app/
│   ├── main.py                        # Crea el API, carga el modelo y registra las rutas
│   ├── api/routes/
│   │   ├── health.py                  # GET  /health
│   │   ├── predict_one_row.py         # POST /predict_one_row
│   │   └── predict_multiple_rows.py   # POST /predict_multiple_rows
│   ├── schemas/prediccion.py          # Contratos de entrada y salida (Pydantic)
│   ├── services/predictor.py          # Carga del pipeline, predicción y advertencias
│   └── core/
│       ├── config.py                  # Rutas, columnas y valores de referencia
│       ├── errores.py                 # Mensajes de validación en español
│       └── logging.py                 # Registro en logs/api.log
├── models/full_pipeline.pkl           # Pipeline completo entrenado (92 MB)
├── predict_future_sales/              # Operador Mapper que necesita el .pkl
├── logs/                              # api.log (no se versiona)
└── requirements.txt
```

## Cómo levantarlo

Requiere **Python 3.14.6**, la misma versión con la que se entrenó el pipeline.

```bash
git clone https://github.com/renemena-ai/predict_future_sales_api.git
cd predict_future_sales_api
python -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload    # http://127.0.0.1:8000
```

- Documentación interactiva (Swagger): http://127.0.0.1:8000/docs
- Al arrancar, la consola muestra `Modelo cargado: full_pipeline.pkl` (tarda unos 10 segundos).

Las versiones de `requirements.txt` coinciden con las del entrenamiento (scikit-learn 1.9.1, feature-engine 1.9.4, pandas 3.1.1, numpy 2.5.4, pyarrow 26.0.1). Con otras versiones el `.pkl` puede no cargar o predecir distinto.

## Archivo del modelo

`models/full_pipeline.pkl` **está incluido en el repositorio** (92 MB, por debajo del límite de 100 MB de GitHub). Es el mismo archivo que genera el notebook `04_model_training_n_tunning.ipynb` del repositorio de investigación. Si se reentrena, basta con copiar el nuevo `models/full_pipeline.pkl` de ese repositorio a esta misma ruta.

La carpeta `predict_future_sales/` contiene el operador `Mapper` del proyecto de investigación. Debe estar en la raíz porque el `.pkl` lo referencia por ese nombre de módulo al cargarse.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/health` | Indica que el API está activo y que el modelo se cargó (200; 503 si no hay modelo) |
| POST | `/predict_one_row` | Predice las ventas mensuales de un par tienda-producto |
| POST | `/predict_multiple_rows` | Predice las ventas mensuales de 1 a 1,000 pares tienda-producto |

### Columnas de entrada

Un objeto JSON plano con las columnas del pipeline. **Todas son obligatorias** en el JSON. Las que el pipeline imputa aceptan `null`; las demás deben traer un valor. Las columnas adicionales (por ejemplo `item_id` o `date_block_num`) se ignoran.

| Columna | Descripción | Tipo | Valores válidos | Acepta `null` |
|---|---|---|---|---|
| `cnt_lag_1` | Unidades vendidas del par hace 1 mes | número | Normalmente 0 a 20 (el pipeline acota a [0, 20]) | Sí: se imputa con la mediana (0) |
| `cnt_lag_2` | Unidades vendidas del par hace 2 meses | número | Igual que `cnt_lag_1` | Sí: mediana |
| `cnt_lag_3` | Unidades vendidas del par hace 3 meses | número | Igual que `cnt_lag_1` | Sí: mediana |
| `cnt_lag_12` | Unidades vendidas del par hace 12 meses | número | Igual que `cnt_lag_1` | Sí: mediana |
| `item_mean_lag_1` | Venta promedio del producto por tienda en el mes anterior | número | ≥ 0 (observado 0 a 268) | Sí: mediana |
| `shop_mean_lag_1` | Venta promedio por producto de la tienda en el mes anterior | número | ≥ 0 (observado 0 a 2.2) | Sí: mediana |
| `cat_mean_lag_1` | Venta promedio de la categoría en el mes anterior | número | ≥ 0 (observado 0 a 268) | Sí: mediana |
| `shop_cat_mean_lag_1` | Venta promedio de la categoría dentro de la tienda en el mes anterior | número | ≥ 0 | Sí: mediana |
| `item_price_last` | Último precio promedio conocido del producto (rublos) | número | > 0 (observado 0.1 a 36,990) | Sí: muestra aleatoria de precios observados |
| `is_new_item` | 1 si el producto nunca se había vendido antes del mes, 0 si sí | entero | 0 o 1 | No |
| `item_age` | Meses desde la primera venta del producto | número | 0 a 34 | No |
| `months_since_last_sale` | Meses desde la última venta del par | número | 1 a 34 | Sí: `null` = nunca vendió; se imputa al final de la cola (66) |
| `month` | Mes del año que se predice | entero | 1 a 12 | No |
| `days_in_month` | Días del mes que se predice | entero | 28 a 31 (debe corresponder a `month`) | No |
| `shop_id` | ID de la tienda | entero | 42 tiendas de `test.csv` (2 a 59) | No |
| `item_category_id` | ID de la categoría del producto | entero | 0 a 83 | No |
| `item_type` | Tipo de producto: texto antes de ` - ` en el nombre de la categoría (en ruso, p. ej. `Игры`, `Кино`) | texto | 20 tipos del catálogo | Sí: se imputa como `Missing` |
| `city` | Ciudad de la tienda: primera palabra del nombre (en ruso, p. ej. `Москва`) | texto | 26 ciudades del catálogo | Sí: `null` = tienda sin ciudad (en línea o digital) |

### Respuestas

`/predict_one_row` (200):

```json
{
  "uuid": "a42d7faa-68da-47a7-95a3-f1b91a479d87",
  "item_cnt_month": 0.6802,
  "timestamp": "2026-12-08 23:55:37"
}
```

`/predict_multiple_rows` (200): un resultado por par, en el mismo orden, con el mismo `timestamp` para todo el lote. Una fila inválida no detiene el lote: trae `item_cnt_month: null` y el motivo en `error`.

```json
[
  {"uuid": "f1101f6a-...", "item_cnt_month": 0.6802, "timestamp": "2026-12-08 23:55:38", "error": null},
  {"uuid": "a3723d06-...", "item_cnt_month": null, "timestamp": "2026-12-08 23:55:38",
   "error": "cnt_lag_1: Se esperaba un número; llegó texto u otro tipo."}
]
```

### Errores

| Código | Cuándo | Cuerpo |
|---|---|---|
| 422 | Falta una columna obligatoria, una columna numérica trae texto o una columna que no se imputa viene en `null` | `detail`: lista con `columna`, `mensaje`, `tipo` y `valor_recibido` |
| 422 | En `/predict_multiple_rows`: el cuerpo no es un arreglo, está vacío o tiene más de 1,000 pares | `detail` con la causa |
| 500 | El modelo genera un valor no numérico o infinito | `detail` con la causa |

## Ejemplos con curl

Un par (Linux y macOS; en Windows PowerShell usar `curl.exe` y comillas dobles escapadas, o probar desde `/docs`):

```bash
curl -X POST http://127.0.0.1:8000/predict_one_row \
  -H "Content-Type: application/json" \
  -d '{"shop_id": 5, "item_id": 5037, "date_block_num": 34,
       "cnt_lag_1": 0, "cnt_lag_2": 1, "cnt_lag_3": 3, "cnt_lag_12": 1,
       "item_mean_lag_1": 0.5952, "shop_mean_lag_1": 0.1943,
       "cat_mean_lag_1": 0.3956, "shop_cat_mean_lag_1": 0.5137,
       "item_price_last": 1499.0, "is_new_item": 0, "item_age": 14,
       "months_since_last_sale": 2, "month": 11, "days_in_month": 30,
       "item_category_id": 19, "item_type": "Игры", "city": "Вологда"}'
```

Varios pares: el cuerpo es un arreglo JSON sin llave contenedora.

```bash
curl -X POST http://127.0.0.1:8000/predict_multiple_rows \
  -H "Content-Type: application/json" \
  -d '[{"shop_id": 5, "cnt_lag_1": 0, "cnt_lag_2": 1, "cnt_lag_3": null,
        "cnt_lag_12": 1, "item_mean_lag_1": 0.5952, "shop_mean_lag_1": 0.1943,
        "cat_mean_lag_1": 0.3956, "shop_cat_mean_lag_1": 0.5137,
        "item_price_last": 1499.0, "is_new_item": 0, "item_age": 14,
        "months_since_last_sale": 2, "month": 11, "days_in_month": 30,
        "item_category_id": 19, "item_type": "Игры", "city": "Вологда"}]'
```

Estado:

```bash
curl http://127.0.0.1:8000/health
```

## Registro (logs)

Cada solicitud queda en `logs/api.log` con su `uuid`. El API **no rechaza valores raros**: los advierte en el log y responde igual. Se registran:

- Tiendas, categorías, tipos de producto o ciudades no vistos en el entrenamiento.
- Columnas que llegaron en `null` y que el pipeline imputa.
- Valores fuera del rango observado en el entrenamiento.
- Predicciones fuera del rango esperado [0, 20].
- Solicitudes rechazadas con 422 y la causa.

El API no valida la coherencia entre columnas (por ejemplo, `month` frente a `days_in_month`); eso le corresponde a la web app.

```
2026-12-08 23:55:38 | INFO    | uuid=c39f7057-... | /predict_one_row | shop_id=5 item_category_id=55
2026-12-08 23:55:38 | WARNING | uuid=c39f7057-... | valores imputados por el pipeline: item_price_last, months_since_last_sale
2026-12-08 23:55:38 | INFO    | uuid=c39f7057-... | item_cnt_month=0.3815
```

## Nota sobre `item_price_last` en `null`

El pipeline imputa el precio faltante (productos nuevos) con una **muestra aleatoria con semilla fija** de los precios observados, como se decidió en el proyecto de investigación. Una misma solicitud siempre devuelve el mismo resultado. Sin embargo, si el precio llega en `null`, la predicción de esa fila puede variar un poco según cuántas filas sin precio vengan en el mismo lote. Las filas con todas sus columnas informadas coinciden con las predicciones del notebook `05_inference_calculation.ipynb` (diferencia menor a 0.0001).
