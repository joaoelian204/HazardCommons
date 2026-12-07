-- Lluvia modelada (reanálisis Open-Meteo) por lugar en los últimos 30 días disponibles: total, días >= 20 mm y días sin dato.
WITH recent AS (
    SELECT * FROM series_observations
    WHERE variable = 'precipitation_sum'
      AND period_start > (SELECT max(period_start) FROM series_observations WHERE variable = 'precipitation_sum' AND value IS NOT NULL) - INTERVAL 30 DAY
)
SELECT location_id,
       round(sum(value), 1)                                  AS lluvia_total_mm,
       count(*) FILTER (WHERE value >= 20)                   AS dias_lluvia_fuerte,
       round(max(value), 1)                                  AS max_diaria_mm,
       count(*) FILTER (WHERE value_status = 'unknown')      AS dias_sin_dato
FROM recent
GROUP BY location_id
ORDER BY lluvia_total_mm DESC NULLS LAST
