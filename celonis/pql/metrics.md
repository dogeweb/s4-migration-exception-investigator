# Knowledge Model KPI Definitions

Each definition below was accepted in the Knowledge Model Metric editor and its
preview returned the observed scalar value on 2026-08-10.

| KPI | Business definition | Verified PQL | Expected / observed Celonis | Status |
|---|---|---|---:|---|
| Total Items | Canonical ECC sales-order line reconciliation items. | `COUNT_TABLE("migration_reconciliation")` | 7,200 / 7,200 | validated |
| Matched Items | Items whose deterministic status is `MATCHED`. | `COUNT(CASE WHEN "migration_reconciliation"."status" = 'MATCHED' THEN 0 ELSE NULL END)` | 7,122 / 7,122 | validated |
| Exception Items | Items whose deterministic status is not `MATCHED`. | `COUNT(CASE WHEN "migration_reconciliation"."status" <> 'MATCHED' THEN 0 ELSE NULL END)` | 78 / 78 | validated |
| Reconciliation Rate | Matched Items divided by Total Items. | `COUNT(CASE WHEN "migration_reconciliation"."status" = 'MATCHED' THEN 0 ELSE NULL END) / COUNT_TABLE("migration_reconciliation")` | 98.9167% / 98.9167% | validated |
| Affected Order Value | Deterministic financial exposure proxy; not confirmed financial loss. | `SUM("migration_reconciliation"."affected_value")` | EUR 599,377.79 / EUR 599,377.79 | validated |
| Critical Exceptions | Exception items with deterministic `CRITICAL` severity. | `COUNT(CASE WHEN "migration_reconciliation"."severity" = 'CRITICAL' THEN 0 ELSE NULL END)` | 3 / 3 | validated |
| High Exceptions | Exception items with deterministic `HIGH` severity. | `COUNT(CASE WHEN "migration_reconciliation"."severity" = 'HIGH' THEN 0 ELSE NULL END)` | 39 / 39 | validated |
| Medium Exceptions | Exception items with deterministic `MEDIUM` severity. | `COUNT(CASE WHEN "migration_reconciliation"."severity" = 'MEDIUM' THEN 0 ELSE NULL END)` | 36 / 36 | validated |

`Reconciliation Rate` uses Percentage with decimals (` ,.2%` in the editor)
and displays 98.92%. `Affected Order Value` uses Decimal format (` ,.2f`) and
unit `EUR`.
