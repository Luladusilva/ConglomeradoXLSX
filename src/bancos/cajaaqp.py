from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from src.bancos.base import BancoBase


class CAJA_AQP(BancoBase):
    """Implementación específica para Caja Arequipa."""

    nombre = "CAJA_AQP"

    def __init__(self, configuracion: Dict[str, Any]) -> None:
        super().__init__(configuracion)

    def generar_tipo_operacion(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        if "Monto" not in dataframe.columns:
            deposito = dataframe.get("Deposito", pd.Series(0, index=dataframe.index)).fillna(0)
            retiro = dataframe.get("Retiro", pd.Series(0, index=dataframe.index)).fillna(0)
            dataframe["Monto"] = deposito - retiro
        if "Concepto" not in dataframe.columns:
            if "Concepto" in dataframe.columns:
                pass
            else:
                concepto_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"concepto"}]
                if concepto_candidates:
                    dataframe["Concepto"] = dataframe[concepto_candidates[0]]
        if "N° Op" not in dataframe.columns:
            numero_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"referencia", "nreferencia", "nroreferencia"}]
            if numero_candidates:
                dataframe["N° Op"] = dataframe[numero_candidates[0]]
        if "Fecha" not in dataframe.columns:
            if "Fecha" in dataframe.columns:
                pass
            else:
                fecha_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"fecha"}]
                if fecha_candidates:
                    dataframe["Fecha"] = dataframe[fecha_candidates[0]]
        dataframe["Tipo Op"] = dataframe["Monto"].apply(lambda value: "Ingreso" if value >= 0 else "Egreso")
        dataframe["Monto"] = dataframe["Monto"].abs()
        return dataframe
