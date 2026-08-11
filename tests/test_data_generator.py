import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.generate_data import DEFECT_COUNTS, SEED, generate


ROOT = Path(__file__).resolve().parents[1]


class DataGeneratorTest(unittest.TestCase):
    def _hashes(self, directory):
        return {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(directory.iterdir())}

    def test_reproducible_for_fixed_seed(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            generate(first, SEED)
            generate(second, SEED)
            self.assertEqual(self._hashes(Path(first)), self._hashes(Path(second)))

    def test_exact_injection_distribution_and_integrity(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            summary = generate(directory)
            self.assertEqual(summary["injected_defects"], DEFECT_COUNTS)
            self.assertEqual(summary["orders"], 2400)
            self.assertEqual(summary["ecc_line_items"], 7200)
            self.assertEqual(summary["s4_line_items"], 7188)

            with (directory / "ECC_VBAP.csv").open(newline="", encoding="utf-8") as handle:
                ecc = list(csv.DictReader(handle))
            with (directory / "S4_VBAP.csv").open(newline="", encoding="utf-8") as handle:
                s4 = list(csv.DictReader(handle))
            ecc_keys = {(row["VBELN"], row["POSNR"]) for row in ecc}
            s4_keys = [(row["VBELN"], row["POSNR"]) for row in s4]
            self.assertEqual(len(ecc_keys), 7200)
            self.assertEqual(len(s4_keys), 7188)
            self.assertEqual(len(s4_keys) - len(set(s4_keys)), 12)

            injected = summary["injected_keys"]
            quantity_keys = {tuple(key) for key in injected["QUANTITY_MISMATCH"]}
            self.assertEqual(len(quantity_keys), 24)
            self.assertTrue(all(int(key[0]) > 1600 and int(key[0]) <= 2400 for key in quantity_keys))
            with (directory / "ECC_VBAK.csv").open(newline="", encoding="utf-8") as handle:
                ecc_orders = {row["VBELN"]: row for row in csv.DictReader(handle)}
            self.assertTrue(all(ecc_orders[key[0]]["VKORG"] == "DE10" for key in quantity_keys))

    def test_summary_is_json_and_all_outputs_exist(self):
        with tempfile.TemporaryDirectory() as temporary:
            generate(temporary)
            expected = {"ECC_VBAK.csv", "ECC_VBAP.csv", "S4_VBAK.csv", "S4_VBAP.csv", "MIGRATION_WAVE.csv", "GENERATION_SUMMARY.json"}
            self.assertEqual({path.name for path in Path(temporary).iterdir()}, expected)
            self.assertTrue(json.loads((Path(temporary) / "GENERATION_SUMMARY.json").read_text(encoding="utf-8"))["synthetic"])


if __name__ == "__main__":
    unittest.main()
