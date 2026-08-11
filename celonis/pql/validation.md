# Knowledge Model PQL Validation

**Status:** `VALIDATED`.

The eight saved Knowledge Model Metrics and unsaved scalar filter previews
matched the frozen Phase 3 acceptance values exactly. The exception-category
preview expressions below were accepted and marked `MET`:

| Exception Type | Verified PQL | Expected / observed |
|---|---|---:|
| MISSING_IN_S4 | `COUNT(CASE WHEN "migration_reconciliation"."exception_type" = 'MISSING_IN_S4' THEN 0 ELSE NULL END)` | 24 / 24 |
| QUANTITY_MISMATCH | `COUNT(CASE WHEN "migration_reconciliation"."exception_type" = 'QUANTITY_MISMATCH' THEN 0 ELSE NULL END)` | 24 / 24 |
| VALUE_MISMATCH | `COUNT(CASE WHEN "migration_reconciliation"."exception_type" = 'VALUE_MISMATCH' THEN 0 ELSE NULL END)` | 18 / 18 |
| DUPLICATE_IN_S4 | `COUNT(CASE WHEN "migration_reconciliation"."exception_type" = 'DUPLICATE_IN_S4' THEN 0 ELSE NULL END)` | 12 / 12 |

The Record Identifier is not required for the new Studio/general Process
Copilot path. No identifier, Calculated Attribute, saved Filter, or duplicate
business logic was introduced.
