-- Qué operaciones produjeron la release, con qué parámetros y sobre qué entradas (huellas SHA-256).
SELECT executed_at, operation_name, operation_parameters, validation_summary,
       json_array_length(input_fingerprints::JSON)  AS entradas,
       json_array_length(output_fingerprints::JSON) AS salidas
FROM transformations
ORDER BY executed_at
