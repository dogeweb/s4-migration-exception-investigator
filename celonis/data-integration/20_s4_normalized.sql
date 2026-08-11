/*
  SparkSQL: number S/4 rows before profiling. The frozen synthetic duplicate
  rows are value-identical; the full business-column ordering is therefore
  sufficient for their retained/excess-value rule.
*/
DROP TABLE IF EXISTS s4_normalized;

CREATE TABLE s4_normalized AS
SELECT
    CAST(vbeln AS STRING) AS vbeln,
    CAST(posnr AS STRING) AS posnr,
    CAST(matnr AS STRING) AS material_id,
    CAST(kwmeng AS DECIMAL(18, 6)) AS s4_quantity,
    CAST(ROUND(CAST(netwr AS DECIMAL(18, 6)), 2) AS DECIMAL(18, 2)) AS s4_value,
    ROW_NUMBER() OVER (
        PARTITION BY vbeln, posnr
        ORDER BY vbeln, posnr, matnr, kwmeng, netwr
    ) AS s4_row_number
FROM s4_vbap;
