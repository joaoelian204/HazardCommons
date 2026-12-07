# connector-open-meteo

**Provee:** un conector por fuente configurada · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Series diarias de [Open-Meteo](https://open-meteo.com/) para una lista de lugares. Un mismo conector sirve para cualquier
variable diaria de cualquier API de Open-Meteo, según la fuente:

| Fuente | API | Variable | Qué es |
|---|---|---|---|
| `open-meteo-precipitation` | Historical Weather | `precipitation_sum` (mm) | Reanálisis/modelo en celda de grilla |
| `open-meteo-river-discharge` | Flood | `river_discharge` (m³/s) | Caudal modelado por GloFAS en la celda más cercana |

```toml
[plugins.settings.connector-open-meteo.variables]
open-meteo-precipitation = "precipitation_sum"

[[plugins.settings.connector-open-meteo.locations]]
id = "guayaquil"
name = "Guayaquil (río Guayas)"
latitude = -2.1894
longitude = -79.8891
```

- Los valores son de **modelo**: `value_status = estimated_by_source`, nunca `observed`.
- Un día sin valor queda `unknown`, nunca 0.
- El lugar de cada respuesta se identifica por las coordenadas exactas de la consulta guardada en bronze.
