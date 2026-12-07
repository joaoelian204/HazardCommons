-- Eventos de gran escala registrados por GDACS en Ecuador, por tipo (las alertas son estimaciones de impacto de GDACS).
SELECT hazard_taxonomy_code,
       count(*)                                   AS eventos,
       min(event_start_utc)::DATE                 AS primero,
       max(event_start_utc)::DATE                 AS ultimo,
       list(DISTINCT json_extract_string(source_specific_attributes, '$.alertlevel')) AS niveles_alerta
FROM physical_events
WHERE source_id = 'gdacs-events'
GROUP BY hazard_taxonomy_code
ORDER BY eventos DESC
