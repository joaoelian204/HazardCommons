#!/usr/bin/env bash
# Piloto Ecuador: USGS + EMSC (incluye soluciones del IG-EPN, Author=QUI) dentro del rectángulo de pipeline.toml,
# procesa ambas fuentes, propone emparejamientos y publica una release con trazabilidad. Fuentes en revisión: solo uso local.
set -euo pipefail

days="${DAYS:-30}"
release="${RELEASE:-ecuador-$(date -u +%Y%m%dT%H%M%SZ)}"
start="$(date -u -d "-${days} days" +%Y-%m-%dT%H:%M:%S)"

for source_id in usgs-earthquakes emsc-earthquakes; do
    hazardcommons ingest "$source_id" --allow-inactive --pilot ecuador --start "$start" --param minmagnitude=2.5
    hazardcommons process "$source_id"
done
hazardcommons match
hazardcommons build "$release"
hazardcommons catalog show
hazardcommons query "SELECT decision, count(*) AS pares, round(avg(distance_km), 1) AS km_promedio,
                            round(avg(time_delta_seconds), 1) AS segundos_promedio
                     FROM match_candidates GROUP BY decision ORDER BY decision"
hazardcommons query "SELECT source_id, count(*) AS eventos FROM physical_events GROUP BY source_id ORDER BY source_id"
