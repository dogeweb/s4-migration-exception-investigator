# Knowledge Model Filters and Attributes

The PQL data browser exposed native `migration_reconciliation` columns for
direct semantic preview. No saved Filter entity was needed for this validation.

| Validation | Verified PQL | Observed Celonis value |
|---|---|---:|
| WAVE_03 affected value | `SUM(CASE WHEN "migration_reconciliation"."wave_id" = 'WAVE_03' THEN "migration_reconciliation"."affected_value" ELSE 0 END)` | EUR 452,926.27 |
| WAVE_03 / DE10 affected value | `SUM(CASE WHEN "migration_reconciliation"."wave_id" = 'WAVE_03' AND "migration_reconciliation"."sales_org" = 'DE10' THEN "migration_reconciliation"."affected_value" ELSE 0 END)` | EUR 402,325.46 |
| WAVE_03 / DE10 share | `SUM(CASE WHEN "migration_reconciliation"."wave_id" = 'WAVE_03' AND "migration_reconciliation"."sales_org" = 'DE10' THEN "migration_reconciliation"."affected_value" ELSE 0 END) / SUM(CASE WHEN "migration_reconciliation"."wave_id" = 'WAVE_03' THEN "migration_reconciliation"."affected_value" ELSE 0 END)` | 88.83% |

The exception-category count formulas and observed values are in
[`validation.md`](validation.md). The redesigned editor did not expose native
attribute metadata editing; no Calculated Attributes were created merely to
duplicate physical columns.
