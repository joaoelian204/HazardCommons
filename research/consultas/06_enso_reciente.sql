-- Fases ENSO de los últimos 12 trimestres (derivadas del ONI de NOAA; la intensidad es una convención, no oficial).
SELECT season_id, round(oni_anomaly, 2) AS oni, phase, is_provisional, strength, consecutive_seasons
FROM enso_phases
ORDER BY period_start DESC
LIMIT 12
