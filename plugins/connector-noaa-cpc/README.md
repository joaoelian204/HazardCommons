# connector-noaa-cpc

**Provee:** conector `noaa-cpc-oni` · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Descarga la tabla del **Oceanic Niño Index (ONI)** de NOAA CPC (`SEAS YR TOTAL ANOM`) y la convierte en una serie temporal
(`series-observations`, variable `oni_anomaly`, unidad `degC`, estado `reported`).

- Convención de año de NOAA: `DJF 1950` = dic-1949 a feb-1950; `NDJ 1950` = nov-1950 a ene-1951.
- La clasificación El Niño / La Niña **no** la hace el conector: es un cálculo derivado (`hazardcommons enso`).
- NOAA puede revisar valores históricos; `hazardcommons changes noaa-cpc-oni` registra esas revisiones.
