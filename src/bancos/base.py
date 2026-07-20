from __future__ import annotations

import importlib
import inspect
import pkgutil
import unicodedata
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional, Type

import pandas as pd

from src.utils.config import COLUMNAS_SALIDA


class BancoBase(ABC):
    """Clase base compartida para todos los bancos."""

    nombre: str = ""

    def __init__(self, configuracion: Dict[str, Any], excel_handler: Optional[Any] = None) -> None:
        self.config = configuracion
        self.excel_handler = excel_handler

    def procesar_archivo(self, archivo: Path) -> pd.DataFrame:
        """Lee, transforma y normaliza un extracto bancario."""
        dataframe = self.extraer(archivo)
        return self.transformar(dataframe)

    def extraer(self, archivo: Path) -> pd.DataFrame:
        """Lee los datos del archivo y los deja listos para transformar."""
        from src.utils.excel import ExcelHandler

        handler = self.excel_handler or ExcelHandler()
        dataframe = handler.read(archivo)
        if dataframe.empty:
            return pd.DataFrame()

        header_row = max(int(self.config.get("header_row", 1)) - 1, 0)
        data_start_row = max(int(self.config.get("data_start_row", 2)) - 1, header_row + 1)

        if len(dataframe.columns) < 2:
            return dataframe.reset_index(drop=True)

        if header_row < len(dataframe.index):
            header_values = [
                str(value).strip() if pd.notna(value) and str(value).strip() else f"Unnamed_{index}"
                for index, value in enumerate(dataframe.iloc[header_row].tolist())
            ]
        else:
            header_values = [f"Unnamed_{index}" for index in range(len(dataframe.columns))]

        if data_start_row >= len(dataframe.index):
            return pd.DataFrame(columns=header_values)

        datos = dataframe.iloc[data_start_row:].copy()
        datos.columns = header_values

        if datos.empty:
            return datos.reset_index(drop=True)

        if any(col in {"Fecha", "Monto", "Saldo"} for col in datos.columns):
            return datos.reset_index(drop=True)

        if self.nombre == "INTERBANK":
            if len(datos.columns) >= 10:
                datos.columns = ["Fecha de operación", "Fecha de proceso", "Nro. de operación", "Movimiento", "Descripción", "Canal", "Cargo", "Abono", "Saldo contable", "Extra"]
                return datos.reset_index(drop=True)

        if self.nombre == "BANBIF":
            if len(datos.columns) >= 5:
                datos.columns = ["Descripción", "Fecha", "No. Referencia", "Monto", "Saldo"]
                return datos.reset_index(drop=True)

        if self.nombre == "CAJA_AQP":
            if len(datos.columns) >= 7:
                datos.columns = ["Fecha", "Hora", "Concepto", "Referencia", "Retiro", "Deposito", "Saldo"]
                return datos.reset_index(drop=True)

        if self.nombre == "BBVA":
            if len(datos.columns) >= 7:
                datos.columns = ["F. Operación", "F. Valor", "Código", "N°. Doc.", "Concepto", "Importe", "Oficina"]
                return datos.reset_index(drop=True)

        candidate_rows = []
        for offset in range(max(0, header_row - 2), min(len(dataframe.index), header_row + 3)):
            candidate = [
                str(value).strip() if pd.notna(value) and str(value).strip() else f"Unnamed_{index}"
                for index, value in enumerate(dataframe.iloc[offset].tolist())
            ]
            candidate_rows.append(candidate)
        for candidate in candidate_rows:
            if any(item.lower() in {"fecha", "monto", "saldo", "concepto", "descripcion"} for item in candidate):
                datos.columns = candidate
                return datos.reset_index(drop=True)

        return datos.reset_index(drop=True)

    def transformar(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Aplica la transformación común a los extractos."""
        dataframe = self.limpiar_dataframe(dataframe)
        dataframe = self.limpiar_texto(dataframe)
        dataframe = self.renombrar(dataframe)
        dataframe = self.normalizar_fechas(dataframe)
        dataframe = self.normalizar_montos(dataframe)
        dataframe = self.generar_tipo_operacion(dataframe)
        dataframe = self.generar_saldo(dataframe)
        dataframe = self.agregar_columnas(dataframe)
        return self.ordenar_columnas(dataframe)

    @abstractmethod
    def generar_tipo_operacion(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Cada banco define cómo derivar el tipo de operación."""

    def generar_saldo(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Permite a un banco sobrescribir la lógica de saldo si fuera necesario."""
        return dataframe

    def limpiar_dataframe(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Elimina filas y columnas vacías."""
        dataframe = dataframe.dropna(how="all")
        dataframe = dataframe.dropna(axis=1, how="all")
        return dataframe.reset_index(drop=True)

    def limpiar_texto(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Normaliza los nombres de columnas y los textos de las celdas."""
        dataframe = dataframe.copy()
        dataframe.columns = [str(column).strip() for column in dataframe.columns]

        for column in dataframe.columns:
            if column in dataframe.columns and not isinstance(dataframe[column], pd.Series):
                continue
            if not pd.api.types.is_object_dtype(dataframe[column].dtype) and not pd.api.types.is_string_dtype(dataframe[column].dtype):
                continue
            dataframe[column] = (
                dataframe[column]
                .fillna("")
                .astype(str)
                .str.strip()
                .str.replace(r"\s+", " ", regex=True)
            )

        return dataframe

    def renombrar(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Aplica el mapeo de columnas definido por configuración."""
        mapping: Dict[str, str] = {}
        seen_targets: set[str] = set()
        for source_name, target_name in self.config.get("columnas", {}).items():
            for column_name in dataframe.columns:
                if column_name in mapping:
                    continue
                if self._coincide_columna(column_name, source_name):
                    if target_name in seen_targets:
                        continue
                    mapping[column_name] = target_name
                    seen_targets.add(target_name)
                    break

        return dataframe.rename(columns=mapping)

    def normalizar_fechas(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Convierte la columna Fecha a tipo fecha sin horario."""
        if "Fecha" in dataframe.columns:
            dataframe["Fecha"] = pd.to_datetime(dataframe["Fecha"], errors="coerce", dayfirst=True).dt.normalize()
        return dataframe

    def normalizar_montos(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Convierte las columnas monetarias a numéricas."""
        posibles = ["Monto", "Saldo", "Cargo", "Abono", "Deposito", "Retiro"]

        for columna in posibles:
            if columna not in dataframe.columns:
                continue

            serie = dataframe[columna]
            if pd.api.types.is_object_dtype(serie.dtype) or pd.api.types.is_string_dtype(serie.dtype):
                serie = (
                    serie.astype(str)
                    .str.replace("S/", "", regex=False)
                    .str.replace(",", "", regex=False)
                    .str.replace(" ", "", regex=False)
                    .str.replace(r"^\((.*)\)$", r"-\1", regex=True)
                )
            dataframe[columna] = pd.to_numeric(serie, errors="coerce").fillna(0)

        return dataframe

    def agregar_columnas(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Agrega las columnas requeridas para la salida consolidada."""
        dataframe["Banco"] = self.config.get("nombre", self.nombre)

        for columna in ["Documento", "Destino (Resp.)"]:
            if columna not in dataframe.columns:
                dataframe[columna] = ""

        return dataframe

    def ordenar_columnas(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Alinea el DataFrame con la estructura de salida final."""
        for columna in COLUMNAS_SALIDA:
            if columna not in dataframe.columns:
                dataframe[columna] = ""
        return dataframe[COLUMNAS_SALIDA]

    @staticmethod
    def _normalizar_texto(value: Any) -> str:
        if pd.isna(value):
            return ""
        text = str(value).strip().lower()
        text = unicodedata.normalize("NFKD", text)
        text = "".join(character for character in text if not unicodedata.combining(character))
        return "".join(character for character in text if character.isalnum())

    @classmethod
    def _coincide_columna(cls, column_name: Any, source_name: str) -> bool:
        normalized_column = cls._normalizar_texto(column_name)
        normalized_source = cls._normalizar_texto(source_name)
        if not normalized_source or not normalized_column:
            return False
        if normalized_column == normalized_source:
            return True
        if normalized_source in normalized_column:
            return True
        if normalized_column in normalized_source:
            return True
        return False


def crear_banco(nombre_banco: str, configuracion: Dict[str, Any]) -> BancoBase:
    """Instancia el banco correspondiente usando el nombre del banco."""
    package_path = Path(__file__).resolve().parent
    for module_info in pkgutil.iter_modules([str(package_path)]):
        if module_info.name in {"__init__", "base"}:
            continue
        module_name = f"src.bancos.{module_info.name}" if package_path.exists() else module_info.name
        module = importlib.import_module(module_name)
        for _, candidate in inspect.getmembers(module, inspect.isclass):
            if candidate is BancoBase or not issubclass(candidate, BancoBase):
                continue
            if getattr(candidate, "nombre", "") == nombre_banco:
                return candidate(configuracion)
    raise ValueError(f"No existe un banco registrado para {nombre_banco}")