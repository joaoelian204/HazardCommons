-- Lluvia modelada de los últimos 30 días disponibles en los 222 cantones de Ecuador (punto representativo oficial), con su provincia.
WITH last_day AS (
    SELECT max(period_start) AS day FROM silver_series_observations
    WHERE variable = 'precipitation_sum' AND location_id LIKE 'canton-%' AND value IS NOT NULL
)
SELECT t.parent_name AS provincia, t.name AS canton,
       round(sum(s.value), 1)                          AS lluvia_30d_mm,
       count(*) FILTER (WHERE s.value >= 20)           AS dias_fuertes,
       count(*) FILTER (WHERE s.value_status = 'unknown') AS dias_sin_dato
FROM silver_series_observations s
JOIN territorial_units t ON s.location_id = 'canton-' || t.code
WHERE s.variable = 'precipitation_sum'
  AND s.period_start > (SELECT day FROM last_day) - INTERVAL 30 DAY
GROUP BY ALL
ORDER BY lluvia_30d_mm DESC NULLS LAST
