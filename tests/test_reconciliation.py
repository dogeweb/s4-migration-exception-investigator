import csv
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from scripts.generate_data import generate
from scripts.reference_reconciliation import OUTPUT_FIELDS, _severity, reconcile, reconcile_rows


class ReconciliationTest(unittest.TestCase):
    def test_severity_thresholds_are_deterministic(self):
        self.assertEqual([_severity(value) for value in ("0.00", "0.01", "4999.99", "5000.00", "19999.99", "20000.00")],
                         ["NONE", "MEDIUM", "MEDIUM", "HIGH", "HIGH", "CRITICAL"])

    def test_quantity_formula_has_zero_guard(self):
        headers = [{"VBELN": "1", "WAVE_ID": "WAVE_01", "VKORG": "DE10"}]
        ecc = [{"VBELN": "1", "POSNR": "000010", "MATNR": "M1", "KWMENG": "0", "NETWR": "100.00"}]
        s4 = [{"VBELN": "1", "POSNR": "000010", "MATNR": "M1", "KWMENG": "2", "NETWR": "100.00"}]
        row = reconcile_rows(headers, ecc, s4)[0]
        self.assertEqual(row["status"], "QUANTITY_MISMATCH")
        self.assertEqual(row["affected_value"], "0.00")

    def test_all_classes_duplicate_precedence_and_affected_values(self):
        headers = [{"VBELN": "1", "WAVE_ID": "WAVE_03", "VKORG": "DE10"}]
        ecc = [{"VBELN": "1", "POSNR": f"0000{i}0", "MATNR": f"M{i}", "KWMENG": "2", "NETWR": "100.00"} for i in range(1, 6)]
        s4 = [
            {"VBELN": "1", "POSNR": "000020", "MATNR": "M2", "KWMENG": "3", "NETWR": "100.00"},
            {"VBELN": "1", "POSNR": "000030", "MATNR": "M3", "KWMENG": "2", "NETWR": "101.00"},
            {"VBELN": "1", "POSNR": "000040", "MATNR": "M4", "KWMENG": "2", "NETWR": "100.00"},
            {"VBELN": "1", "POSNR": "000040", "MATNR": "M4", "KWMENG": "2", "NETWR": "100.00"},
            {"VBELN": "1", "POSNR": "000050", "MATNR": "M5", "KWMENG": "2", "NETWR": "100.00"},
        ]
        rows = reconcile_rows(headers, ecc, s4)
        by_item = {row["item_id"]: row for row in rows}
        self.assertEqual([by_item[f"0000{i}0"]["status"] for i in range(1, 6)], ["MISSING_IN_S4", "QUANTITY_MISMATCH", "VALUE_MISMATCH", "DUPLICATE_IN_S4", "MATCHED"])
        self.assertEqual([by_item[key]["affected_value"] for key in ("000010", "000020", "000030", "000040", "000050")], ["100.00", "50.00", "1.00", "100.00", "0.00"])
        self.assertEqual(len(rows), len({(r["ecc_order_id"], r["item_id"]) for r in rows}))
        self.assertEqual(set(by_item["000050"]), set(OUTPUT_FIELDS))
        self.assertTrue(all(row["exception_type"] == row["status"] for row in rows if row["status"] != "MATCHED"))
        self.assertEqual(sum(Counter(row["status"] for row in rows).values()), len(rows))
        self.assertTrue(all(row["status"] in {"MATCHED", "MISSING_IN_S4", "QUANTITY_MISMATCH", "VALUE_MISMATCH", "DUPLICATE_IN_S4"} for row in rows))

    def test_generated_metrics_grain_concentration_and_physical_count(self):
        with tempfile.TemporaryDirectory() as source, tempfile.TemporaryDirectory() as expected:
            generate(source)
            rows, metrics = reconcile(source, expected)
            self.assertEqual(len(rows), 7200)
            self.assertEqual(metrics["status_counts"], {"MATCHED": 7122, "MISSING_IN_S4": 24, "QUANTITY_MISMATCH": 24, "VALUE_MISMATCH": 18, "DUPLICATE_IN_S4": 12})
            self.assertEqual(metrics["overall"]["exception_items"], 78)
            status_metrics = metrics["affected_value_by_status"]
            self.assertEqual({key: value["count"] for key, value in status_metrics.items()},
                             {"MATCHED": 7122, "MISSING_IN_S4": 24, "QUANTITY_MISMATCH": 24,
                              "VALUE_MISMATCH": 18, "DUPLICATE_IN_S4": 12})
            exposure = float(metrics["overall"]["affected_value_eur"])
            self.assertGreater(exposure, 400000)
            self.assertLess(exposure, 900000)
            severity_counts = {key: value["count"] for key, value in metrics["affected_value_by_severity"].items()}
            self.assertEqual(severity_counts["NONE"], 7122)
            self.assertGreater(severity_counts["MEDIUM"], 0)
            self.assertGreater(severity_counts["HIGH"], 0)
            self.assertGreater(severity_counts["CRITICAL"], 0)
            value_deltas = [float(row["affected_value"]) for row in rows if row["status"] == "VALUE_MISMATCH"]
            self.assertTrue(all(delta > 0 for delta in value_deltas))
            self.assertGreater(len(set(value_deltas)), 1)
            self.assertEqual(sum(metrics["by_wave"][wave]["total_items"] for wave in metrics["by_wave"]), 7200)
            self.assertEqual(sum(metrics["by_sales_org"][org]["total_items"] for org in metrics["by_sales_org"]), 7200)
            self.assertGreaterEqual(metrics["by_wave"]["WAVE_03"]["exception_items"], 40)
            self.assertEqual(metrics["by_sales_org"]["DE10"]["quantity_mismatch"], 24)
            self.assertEqual(metrics["wave_03_de10"]["total_items"], 600)
            self.assertEqual(metrics["wave_03_de10"]["quantity_mismatch"], 24)
            wave03_exposure = float(metrics["by_wave"]["WAVE_03"]["affected_value_eur"])
            segment_exposure = float(metrics["wave_03_de10"]["affected_value_eur"])
            self.assertGreater(wave03_exposure, 250000)
            self.assertLess(wave03_exposure, 500000)
            self.assertGreaterEqual(segment_exposure / wave03_exposure, 0.70)
            self.assertLessEqual(segment_exposure / wave03_exposure, 0.90)
            with (Path(source) / "S4_VBAP.csv").open(newline="", encoding="utf-8") as handle:
                physical_s4_count = sum(1 for _ in csv.DictReader(handle))
                self.assertEqual(physical_s4_count, 7188)
                self.assertEqual(physical_s4_count, 7200 - 24 + 12)
            with (Path(expected) / "MIGRATION_RECONCILIATION_EXPECTED.csv").open(newline="", encoding="utf-8") as handle:
                self.assertEqual(len(list(csv.DictReader(handle))), 7200)
            saved = json.loads((Path(expected) / "EXPECTED_METRICS.json").read_text(encoding="utf-8"))
            self.assertEqual(saved, metrics)


if __name__ == "__main__":
    unittest.main()
