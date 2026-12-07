# Registro de decisiones de arquitectura (ADR)

Cada decisión metodológica o estructural relevante se registra aquí. Un ADR aceptado no se edita:
si cambia la decisión, se escribe uno nuevo que lo sustituye.

| # | Título | Estado |
|---|---|---|
| [0001](0001-microkernel-hexagonal.md) | Core agnóstico: microkernel + arquitectura hexagonal | Aceptado |
| [0002](0002-plugins-entry-points.md) | Descubrimiento de plugins por entry points | Aceptado |
| [0003](0003-configuracion-toml.md) | Configuración en TOML leída con la stdlib | Aceptado |
| [0004](0004-local-first-batch.md) | Local-first y por lotes, sin backend siempre encendido | Aceptado |
| [0005](0005-null-no-es-cero.md) | Null no es cero: estado explícito de cada valor | Aceptado |
| [0006](0006-cifras-documentales-con-procedencia.md) | Extraer cifras documentales conservando procedencia y evidencia | Aceptado |
| [0007](0007-alcance-territorial-por-fila.md) | Alcance territorial por fila en cifras documentales | Aceptado |

## Plantilla

```markdown
# NNNN — Título

- **Estado:** propuesto | aceptado | sustituido por NNNN
- **Fecha:** AAAA-MM-DD

## Contexto
## Decisión
## Consecuencias
## Alternativas consideradas
```
