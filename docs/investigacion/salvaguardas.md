# Salvaguardas analíticas

HazardCommons ayuda a formular mejores preguntas sin hacer afirmaciones científicas no sustentadas.

## Separar observaciones, informes, estimaciones y cálculos

Cada valor se identifica con un [`ValueStatus`](../datos/procedencia.md). El enum puede evolucionar,
pero la distinción se mantiene.

## Denominadores poblacionales y tasas

"Afectados por 10 000 habitantes" es una estadística **derivada**, no una observación. Su
documentación identifica: el numerador y su fuente, el denominador y su fuente, el año de
referencia de la población, el límite geográfico y su versión, si numerador y denominador cubren
el mismo territorio, y la fórmula con su tratamiento de faltantes.

No se comparan tasas entre años o territorios sin considerar cambios de límites, fechas de
referencia de la población y diferencias de cobertura.

## Clima y desastres

Índices climáticos, lluvia, caudal e impactos tienen resoluciones distintas. Toda comparación
documenta ventanas de agregación, líneas base, unidades y cobertura geográfica. Una normalización
como "pérdida por cada 100 mm sobre la lluvia histórica" no se introduce como medida universal
sin una metodología defendible.

## Lenguaje causal

Usar "asociado con", "ocurrió después de" o "coincidente en espacio y tiempo" cuando eso es todo
lo que sostiene la evidencia.

## Sin predicciones ni emergencias

El proyecto es descriptivo y exploratorio. No pronostica amenazas, no calcula alertas oficiales y
no sustituye a las agencias de gestión de emergencias.
