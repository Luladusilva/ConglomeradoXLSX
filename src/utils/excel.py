from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

import pandas as pd

from src.utils.config import EXTRACTOS_DIR, EXTRACTOS_DIR_ALT


class ExcelHandler:
    """Centraliza la lectura y escritura de archivos Excel/CSV."""

    def read(self, archivo: Union[str, Path]) -> pd.DataFrame:
        path = Path(archivo)
        if not path.exists():
            raise FileNotFoundError(f"No existe el archivo: {path}")

        suffix = path.suffix.lower()
        if suffix == ".csv":
            try:
                with path.open("rb") as handle:
                    sample = handle.read(200)
                if b"\xD0\xCF\x11\xE0" in sample or b"PK" in sample:
                    try:
                        return pd.read_excel(path, engine="xlrd")
                    except Exception:
                        return pd.read_excel(path, engine="openpyxl")
                return pd.read_csv(path, encoding="utf-8-sig", sep=";", engine="python")
            except Exception:
                try:
                    return pd.read_csv(path, encoding="latin-1", sep=";", engine="python")
                except Exception:
                    return pd.DataFrame()
        if suffix == ".xls":
            try:
                return pd.read_excel(path, engine="xlrd")
            except Exception:
                try:
                    return pd.read_excel(path, engine="openpyxl")
                except Exception:
                    return pd.DataFrame()
        if suffix in {".xlsx", ".xlsm"}:
            try:
                return pd.read_excel(path, engine="openpyxl")
            except Exception:
                return pd.DataFrame()
        raise ValueError(f"Formato no soportado: {path}")

    def write(self, dataframe: pd.DataFrame, destino: Union[str, Path], sheet_name: str = "Sheet1") -> None:
        path = Path(destino)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = path.with_suffix(path.suffix + ".tmp")
        try:
            with pd.ExcelWriter(temp_path, engine="openpyxl") as writer:
                dataframe.to_excel(writer, sheet_name=sheet_name, index=False)
            if path.exists():
                try:
                    path.unlink()
                except PermissionError:
                    pass
            try:
                temp_path.replace(path)
            except PermissionError:
                pass
        except PermissionError:
            # Si el archivo destino está abierto en Excel, se deja el resultado en el archivo temporal.
            temp_path = path.with_suffix(path.suffix + ".tmp")
            with pd.ExcelWriter(temp_path, engine="openpyxl") as writer:
                dataframe.to_excel(writer, sheet_name=sheet_name, index=False)

    def listar_extractos(self, directorio: Optional[Union[str, Path]] = None) -> list[Path]:
        directories = []
        if directorio is not None:
            directories.append(Path(directorio))
        else:
            directories.extend([EXTRACTOS_DIR, EXTRACTOS_DIR_ALT])
        seen: set[Path] = set()
        result: list[Path] = []
        for directory in directories:
            if not directory.exists():
                continue
            for path in sorted(directory.iterdir()):
                if not path.is_file():
                    continue
                if path.name.startswith("~$"):
                    continue
                if path.suffix.lower() not in {".xlsx", ".xls", ".xlsm", ".csv"}:
                    continue
                resolved = path.resolve()
                if resolved in seen:
                    continue
                seen.add(resolved)
                result.append(path)
        return result
