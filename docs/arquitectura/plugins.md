# Plugins: acoplar, desacoplar y reemplazar

Un plugin es un **paquete Python independiente** dentro de `plugins/`, con su propio `pyproject.toml`.
Se anuncia al core mediante un *entry point* ([ADR 0002](decisiones/0002-plugins-entry-points.md)).

## Anatomía

```text
plugins/mi-plugin/
├── pyproject.toml
├── README.md                 # Provee / Dependencias / Estado / Configuración
└── src/hazardcommons_mi_plugin/
    ├── __init__.py           # clase Plugin + `plugin = Plugin()`
    └── adapter.py            # implementación del puerto; aquí se importa la librería externa
```

```toml
# plugins/mi-plugin/pyproject.toml
[project]
name = "hazardcommons-mi-plugin"
dependencies = ["hazardcommons-core", "libreria-externa>=1.0"]

[project.entry-points."hazardcommons.plugins"]
mi-plugin = "hazardcommons_mi_plugin:plugin"

[tool.uv.sources]
hazardcommons-core = { workspace = true }
```

```python
# src/hazardcommons_mi_plugin/__init__.py
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import TableStore

from hazardcommons_mi_plugin.adapter import MiTableStore


class Plugin:
    name = "mi-plugin"  # debe coincidir con el nombre del entry point
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        ctx.bind(TableStore, lambda: MiTableStore(**ctx.settings))


plugin = Plugin()
```

## Operaciones

| Quiero… | Cómo | ¿Toca el core? |
|---|---|---|
| **Acoplar** un plugin nuevo | Crear `plugins/x/`, añadir `"hazardcommons-x"` a `dependencies` y a `[tool.uv.sources]` del `pyproject.toml` raíz, ejecutar `uv sync`. Con `enabled = ["*"]` se acopla solo. | No |
| **Desacoplar temporalmente** | `disabled = ["x"]` en `hazardcommons.toml` | No |
| **Eliminar** | Quitar la línea de `dependencies` + `uv sync`, y borrar la carpeta si ya no sirve | No |
| **Reemplazar** una tecnología | Nuevo plugin que provea el mismo puerto y pase `tests/contracts/`. Deshabilitar el anterior. | No |
| **Configurar** | `[plugins.settings.x]` en `hazardcommons.toml` → llega como `ctx.settings` | No |
| **Ver qué está acoplado** | `uv run hazardcommons plugins list` | — |

Si dos plugins proveen el mismo puerto, el kernel **falla con un mensaje claro** en vez de elegir
uno en silencio. Para sustituir a propósito el valor por defecto del core (p. ej. `Clock`), usa
`ctx.bind(..., replace=True)`.

## Reglas

- Un plugin importa solo `hazardcommons_core` y su propia librería externa. **Nunca otro plugin.**
- La librería externa se importa en `adapter.py`, no en el core.
- Todo plugin documenta en su README qué puerto provee, de qué depende y en qué estado está.
- Si el puerto tiene clase de contrato, el plugin la usa en `tests/plugins/`.

## Plugins actuales

| Plugin | Provee | Dependencia externa | Estado |
|---|---|---|---|
| `storage-filesystem` | `ArtifactStore`, `Publisher` | ninguna | Implementado y probado |
| `connector-usgs` | conector `usgs-earthquakes` | ninguna | Implementado y probado |
| `http-httpx` | `HttpClient` | httpx | Implementado y probado |
| `tables-polars` | `TableStore` | polars, pyarrow | Implementado y probado |
| `query-duckdb` | `QueryEngine` | duckdb | Implementado y probado |
| `validation-pandera` | `Validator` | pandera | Implementado y probado |
| `connector-fdsn` | un conector por fuente FDSN configurada | ninguna | Implementado y probado |
| `matching-spatiotemporal` | `EventMatcher` | ninguna | Implementado y probado |
