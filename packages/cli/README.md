# `hazardcommons-cli`

La CLI es un adaptador de entrada: convierte comandos de terminal en llamadas a casos de uso del core y no contiene
lógica de negocio. Puede sustituirse por otra interfaz sin acoplar tecnologías al core.

## Comandos

| Grupo | Comandos |
|---|---|
| Fuentes y pipeline | `sources`, `ingest`, `process`, `build` |
| Revisión y calidad | `match`, `review`, `figures` |
| Investigación | `query`, `changes`, `diff`, `cite`, `enso` |
| Catálogo y territorio | `catalog`, `locations` |
| Extensiones | `plugins` |

Consulta la ayuda para ver las opciones disponibles y los argumentos de cada comando:

```bash
uv run hazardcommons --help
uv run hazardcommons ingest --help
uv run hazardcommons figures --help
```

Los conectores disponibles, su configuración y las restricciones conocidas están documentados en
[`config/sources.toml`](../../config/sources.toml) y en sus guías de plugin.
