from __future__ import annotations

from pathlib import Path

from src.core.procesador import Procesador


def main() -> None:
    procesador = Procesador()
    procesador.procesar_todos()


if __name__ == "__main__":
    main()
