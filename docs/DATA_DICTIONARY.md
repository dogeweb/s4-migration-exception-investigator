# Data Dictionary

All fields and identifiers are synthetic. Currency is EUR only.

| Dataset | Purpose | Key fields |
|---|---|---|
| `ECC_VBAK`, `S4_VBAK` | Synthetic sales-order headers | `VBELN`, `WAVE_ID`, `VKORG` |
| `ECC_VBAP`, `S4_VBAP` | Synthetic sales-order items | `VBELN`, `POSNR`, `MATNR`, `KWMENG`, `NETWR` |
| `MIGRATION_WAVE` | Migration-wave reference | `WAVE_ID` |
| `MIGRATION_RECONCILIATION` | Authoritative canonical reconciliation | ECC order + item |

`MIGRATION_RECONCILIATION` contains `wave_id`, `sales_org`, `ecc_order_id`,
`s4_order_id`, `item_id`, `material_id`, `status`, `exception_type`,
`ecc_quantity`, `s4_quantity`, `ecc_value`, `s4_value`, `affected_value`, and
`severity`.

Classification precedence is duplicate, missing, quantity mismatch, value
mismatch, then matched. Affected value is a deterministic demo risk proxy:
missing uses ECC item value; quantity mismatch uses the proportional ECC
unit-value difference with a zero-quantity guard; value mismatch uses absolute
value difference; duplicate uses target value beyond the expected first row.
Severity is CRITICAL at EUR 20,000+, HIGH at EUR 5,000+, MEDIUM above EUR 0,
and NONE at EUR 0.
