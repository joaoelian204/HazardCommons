# Emparejamiento de eventos y relaciones

Emparejar registros de distintas fuentes es una de las partes científicamente más delicadas.
Un algoritmo puede **proponer** que dos registros describen el mismo evento. **Nunca** los
fusiona en silencio ni afirma certeza sin evidencia.

En la arquitectura esto es el puerto `EventMatcher`, que devuelve `MatchCandidate` y no modifica eventos.
Implementado por el plugin `matching-spatiotemporal` (`hazardcommons match`). Los umbrales están en `config/pipeline.toml` y se guardan en cada candidato.

## Etapas

1. **Referencia explícita del proveedor:** usar referencias cruzadas publicadas por la fuente.
2. **Generación de candidatos:** tipo de amenaza, ventana temporal, distancia y mediciones relevantes.
3. **Puntuación:** puntuación documentada a partir de la evidencia disponible.
4. **Decisión:** `confirmed`, `probable`, `rejected` o `unresolved`, según reglas explícitas (`MatchDecision`).
5. **Auditoría:** conservar registros, evidencia, método, versión del algoritmo e historial de revisión.

## Emparejar no es causar

Una inundación ocurrida después de un sismo dentro de cierto radio **no prueba** que el sismo la causara.

Reglas como "a menos de 50 km y 90 días" pueden servir para generar candidatos exploratorios,
pero no son prueba científica. Los umbrales están en `config/pipeline.toml`, deben justificarse
para cada dominio y se muestran al usuario.

Se usa un lenguaje neutro ("asociado temporal o espacialmente", "relación candidata") salvo que
haya evidencia y un método científico defendible.

## Evitar falsa precisión

- No asignar parroquia o cantón solo a partir de una coordenada gruesa sin registrar el método y la incertidumbre.
- No asumir que un punto representa toda el área afectada.
- No interpretar celdas H3 como límites administrativos.
- No comparar totales de impacto con ámbitos geográficos distintos como si fueran equivalentes.
- No asumir que dos informes cubren el mismo periodo de observación.
