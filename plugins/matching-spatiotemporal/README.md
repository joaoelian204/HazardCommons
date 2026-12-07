# matching-spatiotemporal

**Provee:** `EventMatcher` · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Propone pares de eventos de **fuentes distintas** que podrían describir el mismo evento físico.

| Paso | Regla |
|---|---|
| Filtro | Misma `hazard_taxonomy_code`, ambos con coordenadas |
| Ventana | `|Δt| ≤ max_time_delta_seconds` (bisección, O(n log n)) y distancia haversine `≤ max_distance_km` |
| Puntuación | Media de cercanía temporal y espacial, entre 0 y 1. **No es una probabilidad.** |
| Decisión | `probable` solo si la puntuación es al menos `probable_min_score` **y** el par es el único candidato de ambos eventos; si no, `unresolved` |
| Nunca | `confirmed`: requiere referencia explícita del proveedor o revisión humana |

Los umbrales viven en `config/pipeline.toml` y se guardan en cada candidato (columna `thresholds`).
