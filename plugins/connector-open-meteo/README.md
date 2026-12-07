# connector-open-meteo

**Provee:** un conector por fuente configurada · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Series diarias de [Open-Meteo](https://open-meteo.com/) para una lista de lugares. Un mismo conector sirve para cualquier
variable diaria de cualquier API de Open-Meteo, según la fuente:

| Fuente | API | Variable | Qué es |
|---|---|---|---|
| `open-meteo-precipitation` | Historical Weather | `precipitation_sum` (mm) | Reanálisis/modelo en celda de grilla (el tablero fija ERA5) |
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
- Las coordenadas se consultan en lotes de hasta 50 y la respuesta se asocia por orden de ubicación. El lote reduce
  peticiones HTTP, pero no el costo ponderado de Open-Meteo; solicita solo las variables, modelos y períodos necesarios.
- Para precipitación, `models=era5_land` devuelve `null` en este API; usar `models=era5` y describir su grilla (~25 km).
  ERA5-Land tiene mayor resolución, pero Open-Meteo no proporciona sus campos de precipitación.
