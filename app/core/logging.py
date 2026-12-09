"""Configuración del registro de solicitudes en logs/api.log."""

import logging

from app.core.config import RUTA_LOGS

NOMBRE_LOGGER: str = "predict_future_sales_api"


def configurar_logger() -> logging.Logger:
    """Crea (una sola vez) el logger que escribe en logs/api.log.

    Returns:
        Logger con un manejador de archivo y uno de consola.
    """
    logger = logging.getLogger(NOMBRE_LOGGER)
    if logger.handlers:
        return logger

    RUTA_LOGS.parent.mkdir(parents=True, exist_ok=True)
    formato = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    archivo = logging.FileHandler(RUTA_LOGS, encoding="utf-8")
    archivo.setFormatter(formato)
    consola = logging.StreamHandler()
    consola.setFormatter(formato)

    logger.setLevel(logging.INFO)
    logger.addHandler(archivo)
    logger.addHandler(consola)
    logger.propagate = False
    return logger


logger: logging.Logger = configurar_logger()
