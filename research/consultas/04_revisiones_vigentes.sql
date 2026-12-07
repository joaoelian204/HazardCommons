-- Decisión humana vigente por candidato: la revisión más reciente gana; las anteriores siguen en el historial.
SELECT candidate_id, decision, reviewer, reason, reviewed_at
FROM match_reviews
QUALIFY row_number() OVER (PARTITION BY candidate_id ORDER BY reviewed_at DESC) = 1
ORDER BY reviewed_at DESC
