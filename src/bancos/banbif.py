from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from src.bancos.base import BancoBase


class BANBIF(BancoBase):
    """Implementación específica para BanBif."""

    nombre = "BANBIF"

    def __init__(self, configuracion: Dict[str, Any]) -> None:
        super().__init__(configuracion)

    def generar_tipo_operacion(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        if "Monto" not in dataframe.columns:
            monto_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"monto", "importe"}]
            if monto_candidates:
                dataframe["Monto"] = dataframe[monto_candidates[0]]
            else:
                dataframe["Monto"] = dataframe.iloc[:, -2] if len(dataframe.columns) > 2 else pd.Series(0, index=dataframe.index)

        if "Concepto" not in dataframe.columns:
            concepto_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"descripcion", "concepto"}]
            if concepto_candidates:
                dataframe["Concepto"] = dataframe[concepto_candidates[0]]
        if "N° Op" not in dataframe.columns:
            numero_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"noreferencia", "nroreferencia", "nreferencia", "referencia"}]
            if numero_candidates:
                dataframe["N° Op"] = dataframe[numero_candidates[0]]
        if "Fecha" not in dataframe.columns:
            fecha_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"fecha"}]
            if fecha_candidates:
                dataframe["Fecha"] = dataframe[fecha_candidates[0]]
        dataframe["Tipo Op"] = dataframe["Monto"].apply(lambda value: "Ingreso" if value >= 0 else "Egreso")
        dataframe["Monto"] = dataframe["Monto"].abs()
        return dataframe
