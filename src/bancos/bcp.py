from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from src.bancos.base import BancoBase


class BCP(BancoBase):
    """Implementación específica para BCP."""

    nombre = "BCP"

    def __init__(self, configuracion: Dict[str, Any]) -> None:
        super().__init__(configuracion)

    def generar_tipo_operacion(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        if "Monto" not in dataframe.columns:
            monto_candidates = [column for column in dataframe.columns if self._normalizar_texto(column) in {"monto", "importe"}]
            if monto_candidates:
                dataframe["Monto"] = dataframe[monto_candidates[0]]

        dataframe["Tipo Op"] = dataframe["Monto"].apply(lambda value: "Ingreso" if value >= 0 else "Egreso")
        dataframe["Monto"] = dataframe["Monto"].abs()
        return dataframe
    