from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

from src.utils.config import HASH_FILE


class DuplicadoManager:
    """Gestiona la deduplicación mediante hashes persistidos."""

    def __init__(self, historial_path: Path | None = None) -> None:
        self.historial_path = historial_path or HASH_FILE
        self.historial_path.parent.mkdir(parents=True, exist_ok=True)
        self.historico: set[str] = self._cargar_historial()

    def _cargar_historial(self) -> set[str]:
        if not self.historial_path.exists():
            return set()
        with self.historial_path.open(encoding="utf-8") as handle:
            payload = json.load(handle)
        if isinstance(payload, dict):
            return {str(value) for value in payload.values()}
        return {str(item) for item in payload}

    def _generar_hash(self, row: pd.Series) -> str:
        payload = "|".join(
            [
                str(row.get("Banco", "")),
                str(row.get("Fecha", "")),
                str(row.get("Monto", "")),
                str(row.get("Concepto", "")),
                str(row.get("N° Op", "")),
            ]
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def filtrar_nuevos(self, dataframe: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
        """Devuelve los nuevos registros y la cantidad de duplicados encontrados."""
        if dataframe.empty:
            return dataframe.copy(), 0

        dataframe = dataframe.copy()
        dataframe["__hash__"] = dataframe.apply(self._generar_hash, axis=1)

        nuevos = dataframe[~dataframe["__hash__"].isin(self.historico)].copy()
        duplicados = len(dataframe) - len(nuevos)

        if not nuevos.empty:
            self.historico.update(set(nuevos["__hash__"].tolist()))
            self._persistir()

        return nuevos.drop(columns=["__hash__"]), duplicados

    def _persistir(self) -> None:
        serializable = sorted(self.historico)
        self.historial_path.write_text(json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8")
