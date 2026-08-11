# Phase 1 synthetic data

The CSV files in `generated/` are deterministic, synthetic SAP-shaped ECC and
S/4 source tables. They contain EUR-only sales orders across three migration
waves and four sales organizations. They do not contain real SAP or customer
data.

Run `python3 scripts/generate_data.py` from the repository root to regenerate
the files. The generator uses seed `20260810`, injects only the four controlled
defect types recorded in `GENERATION_SUMMARY.json`, and checks source-table
referential integrity before writing output.

## Phase 2 reference reconciliation

Run `python3 scripts/reference_reconciliation.py` to derive the expected
reconciliation CSV and metrics JSON from the generated sources. The canonical
grain is one ECC `VBELN + POSNR`. S/4 duplicates are detected before target
aggregation, with precedence `DUPLICATE_IN_S4`, `MISSING_IN_S4`,
`QUANTITY_MISMATCH`, `VALUE_MISMATCH`, then `MATCHED`.

`affected_value` is a deterministic demo risk proxy, not accounting: matched is
EUR 0; missing uses ECC item `NETWR`; quantity mismatch uses
`ABS(ECC qty - S4 qty) * (ECC NETWR / ECC qty)` with a zero-quantity guard;
value mismatch uses the absolute ECC/S/4 value difference; duplicate uses S/4
`NETWR` for each row beyond the first.
Severity is `CRITICAL` at >= EUR 20,000, `HIGH` at >= EUR 5,000, `MEDIUM`
above zero, otherwise `NONE`. All values are EUR.
