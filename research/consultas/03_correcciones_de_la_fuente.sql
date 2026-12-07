-- Correcciones publicadas por las fuentes entre recuperaciones (atribuidas a la fuente, no a HazardCommons).
SELECT source_id, source_record_id, field, value_before, value_after, retrieved_before, retrieved_after
FROM source_record_changes
ORDER BY retrieved_after DESC, source_record_id
