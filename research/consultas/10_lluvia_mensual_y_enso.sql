-- Lluvia mensual modelada por lugar junto a la fase ENSO del trimestre centrado en ese mes. Es una asociación descriptiva, no una relación causal.
WITH monthly AS (
    SELECT location_id, date_trunc('month', period_start) AS mes, round(sum(value), 1) AS lluvia_mm,
           count(*) FILTER (WHERE value IS NULL) AS dias_sin_dato
    FROM series_observations
    WHERE variable = 'precipitation_sum'
    GROUP BY location_id, mes
)
SELECT m.location_id, m.mes::DATE AS mes, m.lluvia_mm, m.dias_sin_dato,
       e.season_id AS trimestre_oni, round(e.oni_anomaly, 2) AS oni, e.phase
FROM monthly m
LEFT JOIN enso_phases e ON m.mes = e.period_start + INTERVAL 1 MONTH
ORDER BY m.location_id, mes
