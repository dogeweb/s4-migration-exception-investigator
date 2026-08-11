#!/usr/bin/env python3
"""Generate the deterministic, synthetic Phase 1 ECC/S/4 source tables.

This module deliberately stops at source-table generation.  It does not perform
the Phase 2 reconciliation; the defect manifest in GENERATION_SUMMARY.json is
the generator's controlled injection record.
"""

import csv
import json
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

SEED = 20260810
ORDER_COUNT = 2_400
ITEMS_PER_ORDER = 3
WAVES = ("WAVE_01", "WAVE_02", "WAVE_03")
SALES_ORGS = ("DE10", "ES10", "IT10", "FR10")
# Item values are generated from quantity x unit price. The segment multiplier
# is a synthetic commercial mix, not an aggregate adjustment; WAVE_03/DE10 is
# intentionally a higher-value B2B segment for the cutover investigation story.
WAVE_VALUE_MULTIPLIERS = {"WAVE_01": 1, "WAVE_02": 1, "WAVE_03": 1}
SEGMENT_VALUE_MULTIPLIERS = {("WAVE_03", "DE10"): 7}
DEFECT_COUNTS = {
    "MISSING_IN_S4": 24,
    "QUANTITY_MISMATCH": 24,
    "VALUE_MISMATCH": 18,
    "DUPLICATE_IN_S4": 12,
}
HEADER_FIELDS = ["VBELN", "KUNNR", "ERDAT", "WAERK", "NETWR", "VKORG", "WAVE_ID"]
ITEM_FIELDS = ["VBELN", "POSNR", "MATNR", "KWMENG", "NETWR"]


def _write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _money(cents):
    return f"{cents / 100:.2f}"


def _assert_integrity(ecc_headers, ecc_items, s4_headers, s4_items, manifest):
    ecc_orders = {row["VBELN"] for row in ecc_headers}
    s4_orders = {row["VBELN"] for row in s4_headers}
    assert len(ecc_orders) == ORDER_COUNT
    assert ecc_orders == s4_orders
    assert all(row["WAERK"] == "EUR" for row in ecc_headers + s4_headers)
    assert all(row["VBELN"] in ecc_orders for row in ecc_items + s4_items)

    ecc_keys = [(row["VBELN"], row["POSNR"]) for row in ecc_items]
    s4_keys = [(row["VBELN"], row["POSNR"]) for row in s4_items]
    assert len(ecc_keys) == len(set(ecc_keys)) == ORDER_COUNT * ITEMS_PER_ORDER
    s4_counts = Counter(s4_keys)
    duplicate_keys = {key for key, count in s4_counts.items() if count > 1}
    assert len(duplicate_keys) == DEFECT_COUNTS["DUPLICATE_IN_S4"]
    assert len(s4_items) == len(ecc_items) - DEFECT_COUNTS["MISSING_IN_S4"] + DEFECT_COUNTS["DUPLICATE_IN_S4"]
    assert set(manifest) == set(DEFECT_COUNTS)
    assert all(len(keys) == DEFECT_COUNTS[kind] for kind, keys in manifest.items())
    assert not (set(manifest["MISSING_IN_S4"]) & set(manifest["QUANTITY_MISMATCH"]))
    assert not (set(manifest["QUANTITY_MISMATCH"]) & set(manifest["VALUE_MISMATCH"]))


def generate(output_dir=None, seed=SEED):
    """Generate all Phase 1 files and return the JSON-compatible summary."""
    output_dir = Path(output_dir or Path(__file__).resolve().parents[1] / "data" / "generated")
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)

    ecc_items = []
    ecc_headers = []
    by_wave_org = defaultdict(list)
    for order_number in range(1, ORDER_COUNT + 1):
        order_id = f"{order_number:010d}"
        wave = WAVES[(order_number - 1) // (ORDER_COUNT // len(WAVES))]
        sales_org = SALES_ORGS[(order_number - 1) % len(SALES_ORGS)]
        order_items = []
        for item_number in range(1, ITEMS_PER_ORDER + 1):
            quantity = rng.randint(1, 40)
            unit_price_cents = rng.randint(8_000, 50_000)
            multiplier = SEGMENT_VALUE_MULTIPLIERS.get(
                (wave, sales_org), WAVE_VALUE_MULTIPLIERS[wave]
            )
            item = {
                "VBELN": order_id,
                "POSNR": f"{item_number * 10:06d}",
                "MATNR": f"MAT-{rng.randint(1, 500):05d}",
                "KWMENG": quantity,
                "NETWR": _money(quantity * unit_price_cents * multiplier),
            }
            order_items.append(item)
            ecc_items.append(item)
            by_wave_org[(wave, sales_org)].append((order_id, item["POSNR"]))
        ecc_headers.append({
            "VBELN": order_id,
            "KUNNR": f"CUST-{rng.randint(1, 800):05d}",
            "ERDAT": (date(2024, 1, 1) + timedelta(days=rng.randint(0, 365))).isoformat(),
            "WAERK": "EUR",
            "NETWR": _money(sum(round(float(item["NETWR"]) * 100) for item in order_items)),
            "VKORG": sales_org,
            "WAVE_ID": wave,
        })

    all_keys = [(row["VBELN"], row["POSNR"]) for row in ecc_items]
    # The quantity concentration is intentional: every quantity defect is in
    # WAVE_03/DE10, while selection is still driven by a seeded RNG.
    preferred = by_wave_org[("WAVE_03", "DE10")]
    rng.shuffle(preferred)
    preferred_set = set(preferred[:DEFECT_COUNTS["QUANTITY_MISMATCH"]])
    remaining = [key for key in all_keys if key not in preferred_set]
    rng.shuffle(remaining)
    manifest = {"QUANTITY_MISMATCH": sorted(preferred_set)}
    cursor = 0
    for kind in ("MISSING_IN_S4", "VALUE_MISMATCH", "DUPLICATE_IN_S4"):
        manifest[kind] = sorted(remaining[cursor:cursor + DEFECT_COUNTS[kind]])
        cursor += DEFECT_COUNTS[kind]

    defect_by_key = {key: kind for kind, keys in manifest.items() for key in keys}
    s4_items = []
    for item in ecc_items:
        key = (item["VBELN"], item["POSNR"])
        kind = defect_by_key.get(key)
        if kind == "MISSING_IN_S4":
            continue
        target = dict(item)
        if kind == "QUANTITY_MISMATCH":
            target["KWMENG"] = str(int(target["KWMENG"]) + 5)
        elif kind == "VALUE_MISMATCH":
            # A deterministic proportional difference, varying by canonical key.
            ecc_cents = round(float(target["NETWR"]) * 100)
            factor_basis = (int(target["VBELN"]) + int(target["POSNR"])) % 4
            target["NETWR"] = _money(ecc_cents * (110 + factor_basis * 5) // 100)
        s4_items.append(target)
        if kind == "DUPLICATE_IN_S4":
            s4_items.append(dict(target))

    s4_totals = defaultdict(int)
    for item in s4_items:
        s4_totals[item["VBELN"]] += round(float(item["NETWR"]) * 100)
    s4_headers = []
    for header in ecc_headers:
        target = dict(header)
        target["NETWR"] = _money(s4_totals[header["VBELN"]])
        s4_headers.append(target)

    _assert_integrity(ecc_headers, ecc_items, s4_headers, s4_items, manifest)
    canonical_exception_count = sum(len(keys) for keys in manifest.values())
    canonical_matched_count = len(ecc_items) - canonical_exception_count
    canonical_rate = canonical_matched_count / len(ecc_items)
    assert 0.97 <= canonical_rate <= 0.99
    paths = {
        "ECC_VBAK.csv": (HEADER_FIELDS, ecc_headers),
        "ECC_VBAP.csv": (ITEM_FIELDS, ecc_items),
        "S4_VBAK.csv": (HEADER_FIELDS, s4_headers),
        "S4_VBAP.csv": (ITEM_FIELDS, s4_items),
        "MIGRATION_WAVE.csv": (["WAVE_ID", "DESCRIPTION"],
                                [{"WAVE_ID": wave, "DESCRIPTION": "Synthetic sales-order migration wave"} for wave in WAVES]),
    }
    for filename, (fields, rows) in paths.items():
        _write_csv(output_dir / filename, fields, rows)

    summary = {
        "synthetic": True,
        "seed": seed,
        "orders": len(ecc_headers),
        "ecc_line_items": len(ecc_items),
        "s4_line_items": len(s4_items),
        "canonical_ecc_metrics": {
            "matched_line_items": canonical_matched_count,
            "exception_line_items": canonical_exception_count,
            "reconciliation_rate": canonical_rate,
        },
        "waves": list(WAVES),
        "sales_orgs": list(SALES_ORGS),
        "injected_defects": {kind: len(keys) for kind, keys in manifest.items()},
        "injected_keys": {kind: [list(key) for key in keys] for kind, keys in manifest.items()},
        "invariants": {"canonical_ecc_keys_unique": True, "s4_headers_reference_orders": True, "currency_eur_only": True},
    }
    with (output_dir / "GENERATION_SUMMARY.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return summary


if __name__ == "__main__":
    result = generate()
    print(json.dumps({key: result[key] for key in ("seed", "orders", "ecc_line_items", "s4_line_items", "injected_defects")}, sort_keys=True))
