-- Pares propuestos entre fuentes con la magnitud y el tipo de magnitud de cada lado (los tipos pueden diferir: mb, ml, mww...).
SELECT c.decision,
       round(c.score, 3)                   AS puntuacion,
       round(c.distance_km, 1)             AS km,
       round(c.time_delta_seconds, 1)      AS segundos,
       a.source_record_id                  AS registro_a,
       a.primary_metric_value              AS magnitud_a,
       a.primary_metric_unit               AS tipo_a,
       b.source_record_id                  AS registro_b,
       b.primary_metric_value              AS magnitud_b,
       b.primary_metric_unit               AS tipo_b
FROM match_candidates c
JOIN physical_events a ON a.event_id = c.event_a_id
JOIN physical_events b ON b.event_id = c.event_b_id
ORDER BY c.score DESC
