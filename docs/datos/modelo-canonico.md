# Modelo de datos canónico

Pocas entidades estables que evolucionan con versiones explícitas de esquema. Es un punto de
partida lógico: ningún conector tiene por qué aportar todos los campos.

| # | Entidad | Una fila por… | Tipo en el core |
|---|---|---|---|
| 1 | `sources` | Producto o dataset de origen registrado | `Source` |
| 2 | `source_records` | Registro original del proveedor o referencia a un artefacto | `SourceRecord` + `Provenance` |
| 3 | `physical_events` | Evento canónico con identidad defendible | `PhysicalEvent` |
| 4 | `event_source_links` | Vínculo evento canónico ↔ registro de fuente | `EventSourceLink` |
| 5 | `impact_records` | Observación de impacto atribuida a una fuente, para un ámbito definido | `ImpactRecord` |
| 6 | `event_relationships` | Relación entre eventos, sin afirmar causalidad | `EventRelationship` |
| 7 | `transformations` | Operación de procesamiento reproducible | `Transformation` |

Los campos de cada entidad están en `packages/core/src/hazardcommons_core/domain/`. El
[diccionario de datos](diccionario.md) se generará a partir del esquema real.

## Notas por entidad

- **physical_events:** no se fuerza una métrica universal. Magnitud, lluvia, caudal, índice de
  explosividad volcánica y altura de ola de tsunami no son intercambiables. `primary_metric` lleva su unidad.
- **event_source_links:** dos instituciones pueden describir el mismo evento con ids, nombres,
  horas o ubicaciones distintos. Esta tabla conserva cada vínculo con su método y evidencia.
- **impact_records:** `event_id` queda en `None` hasta que exista una asociación defendible.
  No se infieren personas a partir de familias ni al revés.
- **event_relationships:** `causal_claim_status` es `not_established` por defecto.

## Reglas de diseño del esquema

- Unidades explícitas en el nombre del campo o en los metadatos.
- Timestamps normalizados en UTC, conservando la zona horaria original cuando sea relevante.
- Identificadores de origen preservados exactamente como se recibieron.
- Identificadores internos separados de los del proveedor.
- Nunca usar una coordenada o timestamp redondeados como única identidad de un evento.
- `Decimal` donde la precisión lo justifique (coordenadas, pérdidas económicas).
- Los cambios incompatibles de esquema se versionan.
- Todo enum y versión de taxonomía queda documentado.
- Los campos propios de cada fuente se conservan (`source_specific_attributes`) en vez de descartarse.
