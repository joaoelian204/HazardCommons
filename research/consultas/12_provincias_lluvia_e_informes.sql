-- Por provincia: lluvia media de sus cantones en 30 días (modelo) junto al número de informes oficiales de la SNGR y su último corte. Descriptivo.
WITH rain AS (
    SELECT t.parent_name AS provincia, avg(total) AS lluvia_media_30d_mm, count(*) AS cantones
    FROM (
        SELECT location_id, sum(value) AS total FROM silver_series_observations
        WHERE variable = 'precipitation_sum' AND location_id LIKE 'canton-%'
          AND period_start > (SELECT max(period_start) FROM silver_series_observations WHERE variable = 'precipitation_sum' AND value IS NOT NULL) - INTERVAL 30 DAY
        GROUP BY location_id
    ) r JOIN territorial_units t ON r.location_id = 'canton-' || t.code
    GROUP BY ALL
), reports AS (
    SELECT upper(strip_accents(province)) AS provincia_clave, count(*) AS informes_sngr, max(period_end) AS ultimo_corte
    FROM silver_situation_reports WHERE province IS NOT NULL GROUP BY ALL
)
SELECT rain.provincia, rain.cantones, round(rain.lluvia_media_30d_mm, 1) AS lluvia_media_30d_mm,
       coalesce(reports.informes_sngr, 0) AS informes_sngr, reports.ultimo_corte
FROM rain LEFT JOIN reports ON upper(strip_accents(rain.provincia)) = reports.provincia_clave
ORDER BY lluvia_media_30d_mm DESC
