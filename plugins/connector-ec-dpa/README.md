# connector-ec-dpa

**Provee:** conector `ec-mdg-cantons` · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Cantones de Ecuador con su **código DPA oficial**, leídos del shapefile *Organización Territorial Cantonal* del
Ministerio de Gobierno (portal de datos abiertos, CC-BY, límites 2024, UTM 17 Sur).

| Módulo | Qué hace |
|---|---|
| `shapefile.py` | Lector de `.shp` (polígonos) y `.dbf` con la biblioteca estándar |
| `projection.py` | UTM sur → WGS84 (series de Snyder, USGS) |
| `geometry.py` | Área y **punto representativo garantizado dentro del polígono** |
| `connector.py` | Une todo y produce `TerritorialUnit` (dataset `territorial-units`) |

El punto y el área son **derivados**: el método queda en `reference_point_method`. Ese punto alimenta las series por
cantón (`hazardcommons locations export` → `connector-open-meteo`).
