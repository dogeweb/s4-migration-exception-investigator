/*
  Phase 3 source validation for the tenant-verified SparkSQL ETL Engine.
  Raw identifiers and columns are intentionally unquoted and lowercase.
  This query is read-only; compare its returned metrics to the frozen local
  fixtures before materializing derived tables.
*/
WITH ecc_header_key_counts AS (
    SELECT vbeln, COUNT(*) AS row_count
    FROM ecc_vbak
    GROUP BY vbeln
), ecc_item_key_counts AS (
    SELECT vbeln, posnr, COUNT(*) AS row_count
    FROM ecc_vbap
    GROUP BY vbeln, posnr
), s4_header_key_counts AS (
    SELECT vbeln, COUNT(*) AS row_count
    FROM s4_vbak
    GROUP BY vbeln
), s4_item_key_counts AS (
    SELECT vbeln, posnr, COUNT(*) AS row_count
    FROM s4_vbap
    GROUP BY vbeln, posnr
)
SELECT 'SOURCE' AS validation_layer, 'ECC_VBAK' AS entity_name,
       'ROW_COUNT' AS metric_name, CAST(COUNT(*) AS DECIMAL(18, 2)) AS metric_value
FROM ecc_vbak
UNION ALL
SELECT 'SOURCE', 'ECC_VBAK', 'NULL_OR_BLANK_VBELN', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM ecc_vbak WHERE vbeln IS NULL OR TRIM(vbeln) = ''
UNION ALL
SELECT 'SOURCE', 'ECC_VBAK', 'DUPLICATE_VBELN_GROUPS', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM ecc_header_key_counts WHERE row_count > 1
UNION ALL
SELECT 'SOURCE', 'ECC_VBAP', 'ROW_COUNT', CAST(COUNT(*) AS DECIMAL(18, 2)) FROM ecc_vbap
UNION ALL
SELECT 'SOURCE', 'ECC_VBAP', 'NULL_OR_BLANK_CANONICAL_KEY', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM ecc_vbap WHERE vbeln IS NULL OR posnr IS NULL OR TRIM(vbeln) = '' OR TRIM(posnr) = ''
UNION ALL
SELECT 'SOURCE', 'ECC_VBAP', 'DUPLICATE_VBELN_POSNR_GROUPS', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM ecc_item_key_counts WHERE row_count > 1
UNION ALL
SELECT 'SOURCE', 'ECC_VBAP', 'ITEMS_WITHOUT_ECC_HEADER', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM ecc_vbap i LEFT JOIN ecc_vbak h ON h.vbeln = i.vbeln WHERE h.vbeln IS NULL
UNION ALL
SELECT 'SOURCE', 'S4_VBAK', 'ROW_COUNT', CAST(COUNT(*) AS DECIMAL(18, 2)) FROM s4_vbak
UNION ALL
SELECT 'SOURCE', 'S4_VBAK', 'NULL_OR_BLANK_VBELN', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM s4_vbak WHERE vbeln IS NULL OR TRIM(vbeln) = ''
UNION ALL
SELECT 'SOURCE', 'S4_VBAK', 'DUPLICATE_VBELN_GROUPS', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM s4_header_key_counts WHERE row_count > 1
UNION ALL
SELECT 'SOURCE', 'S4_VBAP', 'ROW_COUNT', CAST(COUNT(*) AS DECIMAL(18, 2)) FROM s4_vbap
UNION ALL
SELECT 'SOURCE', 'S4_VBAP', 'NULL_OR_BLANK_CANONICAL_KEY', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM s4_vbap WHERE vbeln IS NULL OR posnr IS NULL OR TRIM(vbeln) = '' OR TRIM(posnr) = ''
UNION ALL
SELECT 'SOURCE', 'S4_VBAP', 'DUPLICATE_VBELN_POSNR_GROUPS', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM s4_item_key_counts WHERE row_count > 1
UNION ALL
SELECT 'SOURCE', 'S4_VBAP', 'ITEMS_WITHOUT_S4_HEADER', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM s4_vbap i LEFT JOIN s4_vbak h ON h.vbeln = i.vbeln WHERE h.vbeln IS NULL
UNION ALL
SELECT 'SOURCE', 'MIGRATION_WAVE', 'ROW_COUNT', CAST(COUNT(*) AS DECIMAL(18, 2)) FROM migration_wave
UNION ALL
SELECT 'SOURCE', 'MIGRATION_WAVE', 'NULL_OR_BLANK_WAVE_ID', CAST(COUNT(*) AS DECIMAL(18, 2))
FROM migration_wave WHERE wave_id IS NULL OR TRIM(wave_id) = '';
