# connector-gdacs

**Provee:** conector `gdacs-events` · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Eventos de [GDACS](https://www.gdacs.org/) para un país (`country = "Ecuador"`): sismos (EQ), inundaciones (FL),
sequías (DR), volcanes (VO), ciclones (TC) e incendios (WF), mapeados a la taxonomía provisional (`hydro.flood`, etc.).

- GDACS cubre eventos de **gran escala**: muchas inundaciones y deslizamientos locales de Ecuador no aparecen.
- `alertlevel`, `alertscore` y la severidad son **estimaciones de impacto potencial** de GDACS, no daños medidos.
- HTTP 204 (sin eventos) se procesa como lista vacía.
- Los sismos de GDACS participan en el emparejamiento con USGS y EMSC (misma taxonomía `geo.earthquake`).
