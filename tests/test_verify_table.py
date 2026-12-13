"""Smoke fixtures plus negative cases for the numeric release check. No CAD calls."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
FIXTURES = TESTS / "cad-verify" / "verify-table-script"
sys.path.insert(0, str(TESTS.parent / "skills" / "cad-verify" / "scripts"))
import verify_table as verify  # noqa: E402

HEADER = "| id | nominal | tolerans |\n|---|---|---|\n"
SPEC = HEADER + "| D1 | 10 | 0 |\n"


def check(nominal, tolerance, measured):
    rows = verify.parse_tables(HEADER + f"| D1 | {nominal} | {tolerance} |")
    _, counts = verify.build(rows, {"D1": measured})
    return counts


class VerifyTableTests(unittest.TestCase):
    def test_documented_fixtures_and_cli_exit_codes(self):
        cases = [
            ("measured-pass.json", 0, "7 GEÇTİ, 0 KALDI, 0 ÖLÇÜLEMEDİ, 0 AÇIK."),
            ("measured-fail.json", 1, "5 GEÇTİ, 1 KALDI, 1 ÖLÇÜLEMEDİ, 0 AÇIK."),
            ("DESIGN_SPEC.md", 2, "hata:"),
        ]
        for name, code, expected in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                report = Path(folder) / "VERIFY_R1.md"
                run = subprocess.run(
                    [sys.executable, verify.__file__, FIXTURES / "DESIGN_SPEC.md", FIXTURES / name,
                     "--out", report], capture_output=True, encoding="utf-8")
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertIn(expected, run.stdout + run.stderr)
                if code == 2:
                    self.assertFalse(report.exists())
                else:
                    self.assertEqual(report.read_text(encoding="utf-8"), run.stdout)

    def test_invalid_table_after_a_valid_table(self):
        for bad in [
            SPEC, HEADER, HEADER + "| `d1` | 11 | 0 |",
            HEADER + "| | 1 | 0 |", HEADER + "| D2 | | 0 |",
            HEADER + "| D2 | 11 |", HEADER + "| D2 | 11 | 0 | extra |",
            HEADER.replace("nominal", "id") + "| D2 | 1 | 0 |",
            HEADER.replace("tolerans", "toleraz") + "| D2 | 1 | 0 |",
            HEADER.replace("---", "?") + "| D2 | 1 | 0 |",
            "| D2 | 1 | 0 |",
        ]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify.parse_tables(SPEC + "\n" + bad)

    def test_no_measurement_table(self):
        with self.assertRaises(ValueError):
            verify.parse_tables("| id | soru |\n|---|---|\n| Q1 | ? |")

    def test_alternative_headers_and_unrelated_tables(self):
        rows = verify.parse_tables("| id | soru |\n|---|---|\n| Q1 | ? |\n\n"
                                   "İD | Beklenen | Tolerans\n:---|---:|---\n`V1` | 1 | 0")
        self.assertEqual([row["id"] for row in rows], ["V1"])
        self.assertEqual(verify.build(rows, {"V1": 1})[1]["GEÇTİ"], 1)

    def test_invalid_measurement_json(self):
        for text in [
            "[]", '{"D1": 1, "D1": 2}', '{"D1":{"value":1, "value":2}}',
            '{"D1": true}', '{"D1": NaN}', '{"D1": 1e400}', '{"D1": [1, Infinity]}',
            '{"D1": 1e-500}', '{"D1": 1.00000000000000001}', '{"": 1}',
            '{"D1": [false, 1]}', '{"D1": [2, 1]}', '{"D1": ["0", 1]}',
            '{"D1": {"how":"x"}}', '{"D1":{"value":1,"how":3}}',
            '{"D1":{"value":1,"how":"x\\n| D2 | 10 | GEÇTİ |"}}',
        ]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                verify.load_measured(text)

    def test_wrong_measurement_for_spec(self):
        for measured in [{"D1": 10, "D2": 3}, {"D1": [9, 10]}, {"D1": "10"}, {"D1": True}]:
            with self.subTest(measured=measured), self.assertRaises(ValueError):
                verify.build(verify.parse_tables(SPEC), measured)
        for nominal in ["2..1", "0...2", "1..3..5", "NaN", "Infinity", "1e400"]:
            with self.subTest(nominal=nominal), self.assertRaises(ValueError):
                check(nominal, "0", [1, 2])
        with self.assertRaises(ValueError):
            check("0..2", "0", 1)
        with self.assertRaises(ValueError):
            check("1", "±" + "9" * 500, 2)

    def test_tolerances_before_display_rounding(self):
        self.assertEqual(check(0.1, "±0.2", 0.3)["GEÇTİ"], 1)
        self.assertEqual(check(0.1, "±0.2", 0.3000000001)["KALDI"], 1)
        self.assertEqual(check(1, "0", 1.0000000001)["KALDI"], 1)
        self.assertEqual(check(1, "+0.1/0", 0.99)["KALDI"], 1)
        self.assertEqual(check(-100, "±0.5%", -100.5)["GEÇTİ"], 1)
        self.assertEqual(check("-1..2", "±0.1", [-1, 2.11])["KALDI"], 1)

    def test_missing_and_unspecified_are_never_approved(self):
        self.assertEqual(verify.build(verify.parse_tables(SPEC), {})[1]["ÖLÇÜLEMEDİ"], 1)
        self.assertEqual(check(1, "0", None)["ÖLÇÜLEMEDİ"], 1)
        for nominal, value in [(1, 1), ("0..1", [0, 1]), ("valid", "valid")]:
            for tol in ["", "belirtilmedi", "-"]:
                with self.subTest(nominal=nominal, tol=tol):
                    self.assertEqual(check(nominal, tol, value)["AÇIK"], 1)
        self.assertEqual(check("valid", "0", "valid")["GEÇTİ"], 1)
        self.assertEqual(check("valid", "0", "invalid")["KALDI"], 1)
