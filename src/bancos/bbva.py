from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from src.bancos.base import BancoBase


class BBVA(BancoBase):
    """Implementación específica para BBVA."""

    nombre = "BBVA"

    def __init__(self, configuracion: Dict[str, Any]) -> None:
        super().__init__(configuracion)

    def generar_tipo_operacion(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        if "Monto" not in dataframe.columns:
            importe_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"monto", "importe"}]
            if importe_candidates:
                dataframe["Monto"] = dataframe[importe_candidates[0]]
        if "Monto" not in dataframe.columns:
            dataframe["Monto"] = 0
        if "Concepto" not in dataframe.columns:
            concepto_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"concepto"}]
            if concepto_candidates:
                dataframe["Concepto"] = dataframe[concepto_candidates[0]]
        if "N° Op" not in dataframe.columns:
            numero_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"codigo", "ndoc", "nodoc", "documento"}]
            if numero_candidates:
                dataframe["N° Op"] = dataframe[numero_candidates[0]]
        if "Fecha" not in dataframe.columns:
            fecha_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"foperacion", "fvalor", "fecha"}]
            if fecha_candidates:
                dataframe["Fecha"] = dataframe[fecha_candidates[0]]
        dataframe["Tipo Op"] = dataframe["Monto"].apply(lambda value: "Ingreso" if value >= 0 else "Egreso")
        dataframe["Monto"] = dataframe["Monto"].abs()
        return dataframe
