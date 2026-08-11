/* SparkSQL: one normalized ECC line per canonical vbeln + posnr key. */
DROP TABLE IF EXISTS ecc_normalized;

CREATE TABLE ecc_normalized AS
SELECT
    CAST(i.vbeln AS STRING) AS vbeln,
    CAST(i.posnr AS STRING) AS posnr,
    CAST(i.matnr AS STRING) AS material_id,
    CAST(i.kwmeng AS DECIMAL(18, 6)) AS ecc_quantity,
    CAST(ROUND(CAST(i.netwr AS DECIMAL(18, 6)), 2) AS DECIMAL(18, 2)) AS ecc_value,
    CAST(h.wave_id AS STRING) AS wave_id,
    CAST(h.vkorg AS STRING) AS sales_org
FROM ecc_vbap i
INNER JOIN ecc_vbak h ON h.vbeln = i.vbeln;
