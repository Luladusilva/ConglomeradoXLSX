from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from src.bancos.base import BancoBase


class INTERBANK(BancoBase):
    """Implementación específica para Interbank."""

    nombre = "INTERBANK"

    def __init__(self, configuracion: Dict[str, Any]) -> None:
        super().__init__(configuracion)

    def generar_tipo_operacion(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        if "Monto" not in dataframe.columns:
            abono = dataframe.get("Abono", pd.Series(0, index=dataframe.index)).fillna(0)
            cargo = dataframe.get("Cargo", pd.Series(0, index=dataframe.index)).fillna(0)
            dataframe["Monto"] = (abono - cargo).abs()
        if "Concepto" not in dataframe.columns:
            concepto_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"movimiento", "descripcion", "concepto"}]
            if concepto_candidates:
                dataframe["Concepto"] = dataframe[concepto_candidates[0]]
            else:
                dataframe["Concepto"] = ""
        if "N° Op" not in dataframe.columns:
            numero_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"nrodeoperacion", "nrodeoperacion", "nrodeoperacion", "operacion"}]
            if numero_candidates:
                dataframe["N° Op"] = dataframe[numero_candidates[0]]
            else:
                dataframe["N° Op"] = ""
        if "Fecha" not in dataframe.columns:
            fecha_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"fechadeoperacion", "fechadeproceso", "fecha"}]
            if fecha_candidates:
                dataframe["Fecha"] = dataframe[fecha_candidates[0]]
            else:
                dataframe["Fecha"] = ""
        dataframe["Tipo Op"] = dataframe["Monto"].apply(lambda value: "Ingreso" if value >= 0 else "Egreso")
        dataframe["Monto"] = dataframe["Monto"].abs()
        return dataframe
