from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[2]

CONFIG_DIR = ROOT / "config"
DATA_DIR = ROOT / "data"
EXTRACTOS_DIR = ROOT / "EXTRACTOS" if (ROOT / "EXTRACTOS").exists() else DATA_DIR / "extractos"
EXTRACTOS_DIR_ALT = DATA_DIR / "extractos"
SALIDA_DIR = DATA_DIR / "salida"
HISTORIAL_DIR = DATA_DIR / "historial"
LOGS_DIR = ROOT / "logs"
CONFIG_FILE = CONFIG_DIR / "bancos.json"
CONSOLIDADO = SALIDA_DIR / "conglomerado.xlsx"
HASH_FILE = HISTORIAL_DIR / "historial_ids.json"

EXTENSIONES_VALIDAS = (".xlsx", ".xls", ".xlsm", ".csv")
ENCODING = "utf-8"
NOMBRE_LOG = "proceso.log"

for path in (ROOT, DATA_DIR, EXTRACTOS_DIR, SALIDA_DIR, HISTORIAL_DIR, LOGS_DIR):
    path.mkdir(parents=True, exist_ok=True)


def _cargar_config() -> Dict[str, Any]:
    with CONFIG_FILE.open(encoding=ENCODING) as handle:
        return json.load(handle)


CONFIG = _cargar_config()
COLUMNAS_SALIDA = CONFIG.get(
    "columnas_salida",
    [
        "Fecha",
        "Tipo Op",
        "Monto",
        "Saldo",
        "N° Op",
        "Documento",
        "Destino (Resp.)",
        "Concepto",
        "Banco",
    ],
)
BANCOS = CONFIG.get("bancos", {})