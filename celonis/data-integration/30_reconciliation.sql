/*
  SparkSQL canonical output: exactly one row per ECC vbeln + posnr.
  Classification precedence: duplicate, missing, quantity, value, matched.
*/
DROP TABLE IF EXISTS migration_reconciliation;

CREATE TABLE migration_reconciliation AS
WITH s4_profile AS (
    SELECT
        vbeln, posnr,
        COUNT(*) AS target_row_count,
        MAX(CASE WHEN s4_row_number = 1 THEN s4_quantity END) AS retained_s4_quantity,
        MAX(CASE WHEN s4_row_number = 1 THEN s4_value END) AS retained_s4_value,
        SUM(CASE WHEN s4_row_number > 1 THEN s4_value ELSE CAST(0 AS DECIMAL(18, 2)) END) AS duplicate_excess_value
    FROM s4_normalized
    GROUP BY vbeln, posnr
), classified AS (
    SELECT
        e.wave_id, e.sales_org, e.vbeln AS ecc_order_id,
        CASE WHEN p.target_row_count IS NULL THEN CAST(NULL AS STRING) ELSE e.vbeln END AS s4_order_id,
        e.posnr AS item_id, e.material_id, e.ecc_quantity,
        p.retained_s4_quantity AS s4_quantity, e.ecc_value, p.retained_s4_value AS s4_value,
        CASE
            WHEN p.target_row_count > 1 THEN 'DUPLICATE_IN_S4'
            WHEN p.target_row_count IS NULL THEN 'MISSING_IN_S4'
            WHEN e.ecc_quantity <> p.retained_s4_quantity THEN 'QUANTITY_MISMATCH'
            WHEN e.ecc_value <> p.retained_s4_value THEN 'VALUE_MISMATCH'
            ELSE 'MATCHED'
        END AS status,
        CAST(ROUND(CASE
            WHEN p.target_row_count > 1 THEN p.duplicate_excess_value
            WHEN p.target_row_count IS NULL THEN e.ecc_value
            WHEN e.ecc_quantity <> p.retained_s4_quantity THEN
                CASE WHEN e.ecc_quantity = 0 THEN CAST(0 AS DECIMAL(18, 2))
                     ELSE ABS(e.ecc_quantity - p.retained_s4_quantity) * (e.ecc_value / e.ecc_quantity) END
            WHEN e.ecc_value <> p.retained_s4_value THEN ABS(e.ecc_value - p.retained_s4_value)
            ELSE CAST(0 AS DECIMAL(18, 2))
        END, 2) AS DECIMAL(18, 2)) AS affected_value
    FROM ecc_normalized e
    LEFT JOIN s4_profile p ON p.vbeln = e.vbeln AND p.posnr = e.posnr
)
SELECT
    wave_id, sales_org, ecc_order_id, s4_order_id, item_id, material_id, status,
    CASE WHEN status = 'MATCHED' THEN CAST(NULL AS STRING) ELSE status END AS exception_type,
    ecc_quantity, s4_quantity, ecc_value, s4_value, affected_value,
    CASE WHEN affected_value >= CAST(20000.00 AS DECIMAL(18, 2)) THEN 'CRITICAL'
         WHEN affected_value >= CAST(5000.00 AS DECIMAL(18, 2)) THEN 'HIGH'
         WHEN affected_value > CAST(0 AS DECIMAL(18, 2)) THEN 'MEDIUM'
         ELSE 'NONE' END AS severity
FROM classified;
