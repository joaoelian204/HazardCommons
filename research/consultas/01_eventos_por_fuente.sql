-- Eventos de la última release por fuente: cuántos, rango temporal y cuántos sin magnitud (unknown, nunca 0).
SELECT source_id,
       count(*)                                                     AS eventos,
       min(event_start_utc)                                         AS desde,
       max(event_start_utc)                                         AS hasta,
       count(*) FILTER (WHERE primary_metric_status = 'unknown')    AS sin_magnitud
FROM physical_events
GROUP BY source_id
ORDER BY source_id
