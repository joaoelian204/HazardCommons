# Registro de fuentes

Archivo: `config/sources.toml`. Validación: `uv run hazardcommons sources validate`.

El estado y los permisos se mantienen por fuente en `config/sources.toml`; aparecer aquí no significa
que una fuente tenga conector, esté disponible o permita redistribuir sus datos. `open-meteo-precipitation`
está activa para uso no comercial con atribución CC BY 4.0; `open-meteo-river-discharge` sigue bajo revisión.

| Dominio | Fuente candidata | `source_id` | Uso potencial | Requisito de onboarding |
|---|---|---|---|---|
| Sismos | [USGS Earthquake Hazards Program](https://earthquake.usgs.gov/) | `usgs-earthquakes` | Catálogos, ubicación, magnitud, profundidad | Endpoint, límites, campos, atribución, términos |
| Multi-amenaza global | [GDACS](https://www.gdacs.org/) | `gdacs-events` | Alertas e información de eventos | ¿Alertas, observaciones o estimaciones? |
| Volcanes | [Smithsonian GVP](https://volcano.si.edu/) | `si-gvp-volcanoes` | Catálogo e historial eruptivo | Mecanismo de descarga, términos, frecuencia |
| Clima y océano | [NOAA CPC](https://www.cpc.ncep.noaa.gov/) | `noaa-cpc-indices` | Índices climáticos | Producto exacto, unidades, metodología |
| Reanálisis | [Copernicus CDS](https://cds.climate.copernicus.eu/) | `copernicus-cds` | Productos de reanálisis | Licencia por dataset, cuenta/API, volumen |
| Capa de acceso meteorológico | [Open-Meteo](https://open-meteo.com/) | `open-meteo` | Acceso a datasets meteorológicos | Documentar el dataset subyacente aparte |
| Impactos | [EM-DAT](https://www.emdat.be/) | `emdat` | Registros de impacto | Registro, uso permitido, **restricciones de redistribución** |
| Impactos | [DesInventar Sendai](https://www.desinventar.net/) | `desinventar` | Pérdidas nacionales y subnacionales | Cobertura, acceso, definiciones |
| Estadística Ecuador | [INEC](https://www.ecuadorencifras.gob.ec/) | `ec-inec` | División administrativa, población | Publicación exacta y versión |
| Sismos/volcanes Ecuador | [IG-EPN](https://www.igepn.edu.ec/) | `ec-igepn` | Catálogos y boletines | Acceso, formatos, reutilización |
| Riesgos Ecuador | [SNGR](https://www.gestionderiesgos.gob.ec/) | `ec-sngr` | Informes de situación e impactos | Cada informe, estructura y reutilización |
| Meteorología Ecuador | [INAMHI](https://www.inamhi.gob.ec/) | `ec-inamhi` | Datos meteorológicos e hidrológicos | Productos, acceso, metadatos |

## Fuentes con conector (Ecuador piloto)

| `source_id` | Institución | Qué aporta | Frecuencia |
|---|---|---|---|
| `sngr-situation-reports` | SNGR | Informes de situación por provincia y cantón | Varias veces al día |
| `ec-mdg-cantons` | Ministerio de Gobierno | 222 cantones con código DPA | Referencia |
| `open-meteo-precipitation` / `open-meteo-river-discharge` | Open-Meteo (modelos) | Lluvia y caudal por cantón | Diaria |
| `noaa-cpc-oni` | NOAA CPC | Índice El Niño / La Niña | Mensual |
| `gdacs-events` | GDACS | Desastres de gran escala | Continua |
| `usgs-earthquakes` / `emsc-earthquakes` | USGS / EMSC (incluye IG-EPN) | Sismos | Continua |

## Vocabulario de estado (`SourceStatus`)

| Estado | Significado |
|---|---|
| `candidate` | Identificada, sin evaluar |
| `under_review` | Se evalúan acceso, esquema o términos legales |
| `active` | Conector probado que cumple el onboarding |
| `degraded` | Intermitente o con un problema conocido |
| `paused` | Ingesta deshabilitada a propósito |
| `retired` | Sin mantenimiento; las releases históricas siguen documentadas |

`active` significa que el conector funciona. **No** significa que la fuente esté completa, libre
de errores ni que sea científicamente suficiente para cualquier pregunta.

Solo `active` y `degraded` se pueden ingerir (`IngestSource`). La CLI falla si una fuente está
marcada `active` con requisitos pendientes.
