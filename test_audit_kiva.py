from pathlib import Path
import tempfile
import unittest

from audit_kiva import audit

class AuditTests(unittest.TestCase):
    def test_synthetic_fixture(self):
        report = audit(Path(__file__).with_name("muestra_sintetica.csv"))
        self.assertEqual(report["filas"], 4)
        self.assertEqual(report["ids_distintos_no_vacios"], 2)
        self.assertEqual(report["id_repetido"], 1)
        self.assertEqual(report["ausentes"]["id"], 1)
        self.assertEqual(report["ausentes"]["funded_time"], 1)
        self.assertEqual(report["codigos_pais_distintos"], 2)
        self.assertEqual(report["codigos_pais_formato_invalido"], 1)
        self.assertEqual(report["filas_importes_validos"], 3)
        self.assertEqual(report["loan_amount_invalido"], 1)
        self.assertEqual(report["financiado_supera_solicitado"], 1)
        self.assertEqual(report["financiacion_anterior_publicacion"], 1)
        self.assertEqual(report["funded_time_invalido"], 1)

    def test_missing_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "incompleto.csv"
            path.write_text("id,country_code\n1,ES\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "loan_amount"):
                audit(path)

    def test_bom_and_short_and_long_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "errores.csv"
            path.write_text("id,loan_amount,funded_amount,country_code,posted_time,funded_time\n"
                            "001\n002,Infinity,NaN,ES,,,sobrante\n", encoding="utf-8-sig")
            report = audit(path)
            self.assertEqual(report["filas_irregulares"], 2)
            self.assertEqual(report["loan_amount_invalido"], 1)
            self.assertEqual(report["funded_amount_invalido"], 1)
            self.assertEqual(report["ausentes"]["funded_amount"], 1)
