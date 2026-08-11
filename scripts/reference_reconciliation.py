#!/usr/bin/env python3
"""Deterministic ECC-to-S/4 reference reconciliation at VBELN+POSNR grain."""

import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATED_DIR = ROOT / "data" / "generated"
EXPECTED_DIR = ROOT / "data" / "expected"
OUTPUT_FIELDS = ["wave_id", "sales_org", "ecc_order_id", "s4_order_id", "item_id", "material_id", "status", "exception_type", "ecc_quantity", "s4_quantity", "ecc_value", "s4_value", "affected_value", "severity"]
STATUSES = ("MATCHED", "MISSING_IN_S4", "QUANTITY_MISMATCH", "VALUE_MISMATCH", "DUPLICATE_IN_S4")
SEVERITY_THRESHOLDS = {"critical_min_eur": "20000.00", "high_min_eur": "5000.00", "medium_min_eur": "0.01"}


def _read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _money(value):
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _format_money(value):
    return f"{_money(value):.2f}"


def _severity(value):
    value = _money(value)
    if value >= Decimal("20000.00"):
        return "CRITICAL"
    if value >= Decimal("5000.00"):
        return "HIGH"
    if value > 0:
        return "MEDIUM"
    return "NONE"


def reconcile_rows(ecc_headers, ecc_items, s4_items):
    """Return one output row per ECC key; index S/4 lists before classifying."""
    headers = {row["VBELN"]: row for row in ecc_headers}
    s4_by_key = defaultdict(list)
    for item in s4_items:  # duplicate detection precedes any target aggregation
        s4_by_key[(item["VBELN"], item["POSNR"])].append(item)

    rows = []
    for ecc in sorted(ecc_items, key=lambda row: (row["VBELN"], row["POSNR"])):
        targets = s4_by_key.get((ecc["VBELN"], ecc["POSNR"]), [])
        target = targets[0] if targets else None
        ecc_value = _money(ecc["NETWR"])
        if not targets:
            status, affected = "MISSING_IN_S4", ecc_value
        elif len(targets) > 1:
            status = "DUPLICATE_IN_S4"
            affected = sum((_money(item["NETWR"]) for item in targets[1:]), Decimal("0.00"))
        elif Decimal(ecc["KWMENG"]) != Decimal(target["KWMENG"]):
            ecc_quantity = Decimal(ecc["KWMENG"])
            quantity_delta = abs(ecc_quantity - Decimal(target["KWMENG"]))
            unit_value = ecc_value / ecc_quantity if ecc_quantity else Decimal("0.00")
            status, affected = "QUANTITY_MISMATCH", quantity_delta * unit_value
        elif ecc_value != _money(target["NETWR"]):
            status, affected = "VALUE_MISMATCH", abs(ecc_value - _money(target["NETWR"]))
        else:
            status, affected = "MATCHED", Decimal("0.00")
        rows.append({
            "wave_id": headers[ecc["VBELN"]]["WAVE_ID"], "sales_org": headers[ecc["VBELN"]]["VKORG"],
            "ecc_order_id": ecc["VBELN"], "s4_order_id": target["VBELN"] if target else "",
            "item_id": ecc["POSNR"], "material_id": ecc["MATNR"], "status": status,
            "exception_type": "" if status == "MATCHED" else status, "ecc_quantity": ecc["KWMENG"],
            "s4_quantity": target["KWMENG"] if target else "", "ecc_value": _format_money(ecc_value),
            "s4_value": _format_money(target["NETWR"]) if target else "",
            "affected_value": _format_money(affected), "severity": _severity(affected),
        })
    return rows


def _summarize(rows):
    rows = list(rows)
    counts = Counter(row["status"] for row in rows)
    affected = sum((_money(row["affected_value"]) for row in rows), Decimal("0.00"))
    return {
        "total_items": len(rows), "matched_items": counts["MATCHED"],
        "exception_items": len(rows) - counts["MATCHED"],
        "reconciliation_rate": round(counts["MATCHED"] / len(rows), 6) if rows else 0,
        "missing_in_s4": counts["MISSING_IN_S4"], "quantity_mismatch": counts["QUANTITY_MISMATCH"],
        "value_mismatch": counts["VALUE_MISMATCH"], "duplicate_in_s4": counts["DUPLICATE_IN_S4"],
        "affected_value_eur": _format_money(affected),
        "critical_exceptions": sum(row["severity"] == "CRITICAL" for row in rows),
    }


def _metrics(rows):
    rows = list(rows)
    by_wave = {key: _summarize(row for row in rows if row["wave_id"] == key) for key in sorted({r["wave_id"] for r in rows})}
    by_sales_org = {key: _summarize(row for row in rows if row["sales_org"] == key) for key in sorted({r["sales_org"] for r in rows})}
    affected_value_by_status = {}
    for status in STATUSES:
        selected = [row for row in rows if row["status"] == status]
        affected_value_by_status[status] = {
            "count": len(selected),
            "affected_value_eur": _format_money(sum((_money(row["affected_value"]) for row in selected), Decimal("0.00"))),
        }
    affected_value_by_severity = {}
    for severity in ("NONE", "MEDIUM", "HIGH", "CRITICAL"):
        selected = [row for row in rows if row["severity"] == severity]
        affected_value_by_severity[severity] = {
            "count": len(selected),
            "affected_value_eur": _format_money(sum((_money(row["affected_value"]) for row in selected), Decimal("0.00"))),
        }
    return {
        "rules": {
            "canonical_grain": "ECC VBELN + POSNR",
            "classification_precedence": ["DUPLICATE_IN_S4", "MISSING_IN_S4", "QUANTITY_MISMATCH", "VALUE_MISMATCH", "MATCHED"],
            "affected_value": {"MATCHED": "0.00", "MISSING_IN_S4": "ECC item NETWR", "QUANTITY_MISMATCH": "ABS(ECC qty - S4 qty) * (ECC NETWR / ECC qty), zero if ECC qty is zero", "VALUE_MISMATCH": "ABS(ECC NETWR - S4 NETWR)", "DUPLICATE_IN_S4": "sum of S4 NETWR beyond the first target row"},
            "severity_thresholds_eur": SEVERITY_THRESHOLDS,
        },
        "overall": _summarize(rows),
        "status_counts": {status: Counter(row["status"] for row in rows)[status] for status in STATUSES},
        "affected_value_by_status": affected_value_by_status,
        "affected_value_by_severity": affected_value_by_severity,
        "by_wave": by_wave, "by_sales_org": by_sales_org,
        "wave_03_de10": _summarize(row for row in rows if row["wave_id"] == "WAVE_03" and row["sales_org"] == "DE10"),
    }


def reconcile(input_dir=GENERATED_DIR, output_dir=EXPECTED_DIR):
    input_dir, output_dir = Path(input_dir), Path(output_dir)
    rows = reconcile_rows(_read_csv(input_dir / "ECC_VBAK.csv"), _read_csv(input_dir / "ECC_VBAP.csv"), _read_csv(input_dir / "S4_VBAP.csv"))
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "MIGRATION_RECONCILIATION_EXPECTED.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    metrics = _metrics(rows)
    with (output_dir / "EXPECTED_METRICS.json").open("w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return rows, metrics


if __name__ == "__main__":
    rows, metrics = reconcile()
    print(json.dumps({"rows": len(rows), "overall": metrics["overall"]}, sort_keys=True))
