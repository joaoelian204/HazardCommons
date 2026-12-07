#!/usr/bin/env bash
# Pipeline completo contra USGS en vivo: ingest -> process -> build -> catalog -> query. Usa --allow-inactive porque la fuente sigue en revisión.
set -euo pipefail

release="${RELEASE:-demo-$(date -u +%Y%m%dT%H%M%SZ)}"

hazardcommons sources validate
hazardcommons ingest usgs-earthquakes --allow-inactive --param minmagnitude=2.5
hazardcommons process usgs-earthquakes
hazardcommons build "$release"
hazardcommons catalog show
hazardcommons query "SELECT source_record_id, event_start_utc, round(primary_metric_value, 1) AS magnitude, primary_metric_unit
                     FROM physical_events ORDER BY primary_metric_value DESC NULLS LAST LIMIT 5"
