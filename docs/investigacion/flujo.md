# Flujo de investigación reproducible

Comandos de la fase 3, pensados para que otra persona pueda rastrear, verificar y citar un resultado.

| Necesito… | Comando | Qué garantiza |
|---|---|---|
| Saber si la fuente corrigió algo | `hazardcommons changes <source_id>` | Compara cada registro con su versión anterior en bronze. El cambio se atribuye **a la fuente**. Que un registro no aparezca en una recuperación posterior **no** se interpreta como borrado. |
| Ver qué cambió entre dos releases | `hazardcommons diff r1 r2 [--dataset ...]` | Registros añadidos, eliminados y campos modificados. Ignora los metadatos de procesamiento (hora de recuperación, versión del pipeline). |
| Confirmar o rechazar un par | `hazardcommons review <candidate_id> --decision confirmed --reviewer ... --reason ...` | Solo una persona confirma. Es de solo agregado: queda el historial y la revisión más reciente es la vigente. |
| Citar los datos | `hazardcommons cite [--release r] [--format bibtex]` | Usa solo metadatos verificados de `sources.toml`; lo que falta se marca como **pendiente de verificar**. La fecha de consulta es la recuperación real más reciente de cada fuente. |
| Consultas versionadas | `scripts/research.sh` o `docker compose run --rm research` | Ejecuta `research/consultas/*.sql` sobre la última release, con las horas siempre en UTC. |
| Una consulta propia | `hazardcommons query --file mi_consulta.sql` | Vistas: `physical_events`, `match_candidates`, `match_reviews`, `source_record_changes`, `transformations`. |

## Datasets que publica una release

| Dataset | Obligatorio | Contenido |
|---|---|---|
| `physical-events` | Sí | Eventos normalizados con procedencia |
| `event-match-candidates` | No | Pares propuestos, con evidencia y umbrales |
| `match-reviews` | No | Decisiones humanas |
| `source-record-changes` | No | Correcciones publicadas por las fuentes |
| `transformations` | No | Qué operación produjo qué, con huellas SHA-256 |

## Para reproducir un resultado

1. Anota la release (`hazardcommons catalog show`) y su cita (`hazardcommons cite`).
2. Guarda el archivo `.sql` que usaste.
3. Comprueba las huellas en `transformations` y los `sha256` del `manifest.json`.
