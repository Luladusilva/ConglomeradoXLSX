from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd

from src.bancos.base import BancoBase, crear_banco
from src.core.consolidador import Consolidador
from src.utils.config import BANCOS, EXTRACTOS_DIR
from src.utils.excel import ExcelHandler


class Procesador:
    """Orquesta la lectura, transformación y consolidación de los extractos."""

    def __init__(self) -> None:
        self.consolidador = Consolidador()
        self.excel_handler = ExcelHandler()

    def procesar_todos(self, directorio: str | Path | None = None) -> pd.DataFrame:
        archivos = self.excel_handler.listar_extractos(directorio)
        for archivo in archivos:
            self.procesar_archivo(archivo)
        self.consolidador.guardar()
        return self.consolidador.df.copy()

    def procesar_archivo(self, archivo: str | Path) -> pd.DataFrame:
        path = Path(archivo)
        banco_name = self.detectar_banco(path)
        configuracion = BANCOS[banco_name]
        banco = crear_banco(banco_name, configuracion)
        dataframe = banco.procesar_archivo(path)
        self.consolidador.agregar(dataframe)
        self.consolidador.guardar()
        return dataframe

    @staticmethod
    def detectar_banco(archivo: str | Path) -> str:
        path = Path(archivo)
        if not path.exists():
            raise FileNotFoundError(f"No existe el archivo: {path}")

        nombre_archivo = path.name.upper()
        if "CAJA" in nombre_archivo or "AREQUIPA" in nombre_archivo:
            return "CAJA_AQP"

        for nombre_banco, configuracion in BANCOS.items():
            if nombre_banco.upper() in nombre_archivo:
                return nombre_banco

        for nombre_banco, configuracion in BANCOS.items():
            firma = {str(item).strip().lower() for item in configuracion.get("firma", [])}
            if not firma:
                continue
            try:
                dataframe = pd.read_excel(path, nrows=15, header=None)
            except Exception:
                continue

            for row in dataframe.head(10).itertuples(index=False, name=None):
                valores = {str(value).strip().lower() for value in row if pd.notna(value) and str(value).strip()}
                if firma.issubset(valores):
                    return nombre_banco

            if path.suffix.lower() == ".csv":
                try:
                    texto = path.read_text(encoding="utf-8-sig")
                except Exception:
                    continue
                if firma.issubset({valor for valor in texto.lower().split() if valor}):
                    return nombre_banco

        raise ValueError(f"No se pudo identificar el banco del archivo {path.name}")
