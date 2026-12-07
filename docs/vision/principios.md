# Principios del proyecto

Cada principio tiene una consecuencia concreta en el código o en el proceso.

| # | Principio | Dónde se aplica |
|---|---|---|
| 1 | **Las fuentes originales son la autoridad.** Cada observación se atribuye a su institución y registro original. HazardCommons nunca presenta sus registros como oficiales. | `Provenance`, `SourceRecord.payload` |
| 2 | **Nunca fabricar información faltante.** Desconocido ≠ cero. Los valores derivados se marcan como derivados, con fórmula y entradas. Las estimaciones de una fuente se etiquetan como estimaciones de esa fuente. | `Measured`, `ValueStatus` ([ADR 0005](../arquitectura/decisiones/0005-null-no-es-cero.md)) |
| 3 | **Preservar el material de origen y documentar transformaciones.** Bronze inmutable con checksum. Si los términos no permiten retener el archivo, se guardan solo metadatos. | `ArtifactStore`, `Transformation` |
| 4 | **Separar observaciones físicas de impactos humanos.** La magnitud no describe a las personas afectadas. Se enlazan solo con evidencia documentada. | `PhysicalEvent` vs `ImpactRecord` |
| 5 | **Hacer visible la incertidumbre.** Coincidir en espacio y tiempo no prueba causalidad. | `MatchCandidate`, `CausalClaimStatus` |
| 6 | **Reproducibilidad antes que dashboards espectaculares.** Datos confiables, esquemas estables y exportaciones usables van primero. | Manifiesto, versiones de pipeline y esquema |
| 7 | **Diseñar primero para un solo mantenedor.** Comprensible, barato y testeable en hardware común. | Local-first ([ADR 0004](../arquitectura/decisiones/0004-local-first-batch.md)), core sin dependencias |

## Lo que HazardCommons es y lo que no es

| Es | No es |
|---|---|
| Un catálogo abierto y una capa de integración | Una autoridad gubernamental o científica oficial |
| Una forma de descubrir y reutilizar datasets de origen | El productor original de las observaciones |
| Un pipeline de transformación documentado | Un sistema que corrige datos de origen en silencio |
| Una ayuda para investigación reproducible | Un sustituto de la revisión científica por pares |
| Una herramienta de análisis exploratorio | Un motor de inferencia causal por defecto |
| Un kit de datos local-first | Un servicio de alerta de emergencias |
| Una plataforma que enlaza evidencia de origen | Una garantía de que cada fuente está completa o al día |
