from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

from src.core.duplicados import DuplicadoManager
from src.utils.config import CONSOLIDADO, HASH_FILE
from src.utils.excel import ExcelHandler


class Consolidador:
    """Consolida los movimientos y persiste el archivo final."""

    def __init__(self, consolidado_path: Optional[Path] = None, historial_path: Optional[Path] = None) -> None:
        self.consolidado_path = consolidado_path or CONSOLIDADO
        self.historial_path = historial_path or HASH_FILE
        self.excel_handler = ExcelHandler()
        self.manager = DuplicadoManager(historial_path=self.historial_path)
        self.df = self._leer_consolidado()

    def _leer_consolidado(self) -> pd.DataFrame:
        if not self.consolidado_path.exists():
            return pd.DataFrame()
        return self.excel_handler.read(self.consolidado_path)

    def agregar(self, nuevo_df: pd.DataFrame) -> pd.DataFrame:
        """Agrega datos nuevos y elimina duplicados."""
        if nuevo_df.empty:
            return self.df.copy()

        nuevos, _duplicados = self.manager.filtrar_nuevos(nuevo_df)
        if self.df.empty:
            self.df = nuevos.copy()
        elif not nuevos.empty:
            self.df = pd.concat([self.df, nuevos], ignore_index=True)
        self.ordenar()
        return self.df.copy()

    def ordenar(self) -> pd.DataFrame:
        """Ordena el consolidado por fecha."""
        if "Fecha" in self.df.columns:
            self.df = self.df.sort_values(by=["Fecha", "Banco", "N° Op"], na_position="last")
        return self.df.reset_index(drop=True)

    def guardar(self) -> None:
        """Persiste el consolidado ordenado."""
        self.ordenar()
        self.consolidado_path.parent.mkdir(parents=True, exist_ok=True)
        self.excel_handler.write(self.df, self.consolidado_path)
