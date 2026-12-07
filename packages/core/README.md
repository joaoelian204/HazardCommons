# hazardcommons-core

Núcleo agnóstico de HazardCommons. Solo usa la biblioteca estándar de Python.

| Módulo | Responsabilidad | Puede importar |
|---|---|---|
| `domain/` | Entidades y reglas del dominio (procedencia, `null ≠ 0`, estados) | nada del proyecto |
| `ports/` | Contratos (`Protocol`) que los plugins implementan | `domain` |
| `config/` | Lectura de `hazardcommons.toml` y `sources.toml` (`tomllib`) | `ports`, `domain` |
| `kernel/` | Registro de puertos, carga y descarga de plugins | `config`, `ports`, `domain` |
| `application/` | Casos de uso (ingest, process, build) orquestando puertos | todo lo anterior |

Las reglas se verifican con `import-linter` (`uv run lint-imports`) y con
`tests/architecture/`. Documentación completa: `docs/arquitectura/core.md`.
