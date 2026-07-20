from pathlib import Path

import pandas as pd
import openpyxl as openpyxl

from utils.config import BANCOS


def detectar_banco(archivo: Path) -> str:
    """
    Detecta el banco comparando las columnas firma.
    """

    for nombre, cfg in BANCOS.items():

        header = cfg["header_row"] - 1

        try:

            df = openpyxl.load_workbook(
                read_only=True,
                data_only=True
            )

        except Exception:
            continue

        columnas = {
            str(c).strip()
            for c in df.columns
        }

        firma = set(cfg["firma"])

        if firma.issubset(columnas):

            return nombre

    raise ValueError(
        f"No se pudo identificar el banco del archivo {archivo.name}"
    )