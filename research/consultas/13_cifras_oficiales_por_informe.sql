-- Cifras oficiales de la SNGR extraídas de cada informe (personas, viviendas, fallecidos), con su estado de revisión vigente.
WITH latest_review AS (
    SELECT figure_id, decision FROM figure_reviews
    QUALIFY row_number() OVER (PARTITION BY figure_id ORDER BY reviewed_at DESC) = 1
)
SELECT f.territory, f.territorial_scope AS alcance, f.period_end AS corte,
       max(f.value) FILTER (WHERE f.indicator = 'fallecidos')          AS fallecidos,
       max(f.value) FILTER (WHERE f.indicator = 'personas_afectadas')  AS personas_afectadas,
       max(f.value) FILTER (WHERE f.indicator = 'viviendas_afectadas') AS viviendas_afectadas,
       max(f.value) FILTER (WHERE f.indicator = 'eventos_adversos')    AS eventos,
       bool_or(f.value_status = 'estimated_by_source')                 AS incluye_estimaciones,
       coalesce(any_value(r.decision), 'pendiente')                    AS revision
FROM reported_figures f LEFT JOIN latest_review r USING (figure_id)
GROUP BY ALL
ORDER BY corte DESC NULLS LAST, territory
