from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.utils.config import LOGS_DIR, NOMBRE_LOG


class Logger:
    """Gestor simple de logs para el ETL."""

    def __init__(self, nombre: str = "etl") -> None:
        self.logger = logging.getLogger(nombre)
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.FileHandler(LOGS_DIR / NOMBRE_LOG, encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
            self.logger.addHandler(handler)

    def info(self, message: str) -> None:
        self.logger.info(message)

    def error(self, message: str) -> None:
        self.logger.error(message)

    def iniciar(self, archivo: str | Path) -> None:
        self.info(f"Inicio procesamiento: {Path(archivo).name}")

    def finalizar(self, archivo: str | Path, registros: int, tiempo_segundos: float) -> None:
        self.info(f"Fin procesamiento: {Path(archivo).name} registros={registros} tiempo_segundos={tiempo_segundos:.2f}")
