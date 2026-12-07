-- Caudal modelado (GloFAS vía Open-Meteo): último valor frente a la media y el máximo del periodo descargado. No es un umbral oficial de inundación.
SELECT location_id,
       max(period_start) FILTER (WHERE value IS NOT NULL)          AS ultimo_dia,
       round(arg_max(value, period_start) FILTER (WHERE value IS NOT NULL), 2) AS caudal_ultimo_m3s,
       round(avg(value), 2)                                         AS caudal_medio_m3s,
       round(max(value), 2)                                         AS caudal_max_m3s,
       round(arg_max(value, period_start) FILTER (WHERE value IS NOT NULL) / nullif(avg(value), 0), 2) AS ultimo_sobre_media
FROM series_observations
WHERE variable = 'river_discharge'
GROUP BY location_id
ORDER BY ultimo_sobre_media DESC NULLS LAST
