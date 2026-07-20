import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.core.duplicados import DuplicadoManager


class TestDuplicados(unittest.TestCase):
    def test_filtrar_nuevos_persiste_hash_y_elimina_duplicados(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            historial_path = Path(tmp_dir) / "historial_ids.json"
            manager = DuplicadoManager(historial_path=historial_path)

            dataframe = pd.DataFrame(
                [
                    {
                        "Banco": "BCP",
                        "Fecha": "2024-01-01",
                        "Monto": 100.0,
                        "Concepto": "Pago",
                        "N° Op": "001",
                    },
                    {
                        "Banco": "BCP",
                        "Fecha": "2024-01-01",
                        "Monto": 100.0,
                        "Concepto": "Pago",
                        "N° Op": "001",
                    },
                ]
            )

            nuevos, duplicados = manager.filtrar_nuevos(dataframe)

            self.assertEqual(len(nuevos), 1)
            self.assertEqual(duplicados, 1)
            self.assertTrue(historial_path.exists())

            with historial_path.open(encoding="utf-8") as handle:
                stored = json.load(handle)

            self.assertEqual(len(stored), 1)


if __name__ == "__main__":
    unittest.main()
