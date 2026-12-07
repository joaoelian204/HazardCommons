#!/usr/bin/env bash
# Piloto multiamenaza de Ecuador: sismos (USGS + EMSC), El Niño/La Niña (NOAA ONI), lluvia y caudal de ríos (Open-Meteo)
# y desastres de gran escala (GDACS). Procesa, clasifica fases ENSO, empareja sismos y publica una release. Uso local.
set -euo pipefail

seismic_days="${SEISMIC_DAYS:-30}"
weather_days="${WEATHER_DAYS:-90}"
release="${RELEASE:-ecuador-multiamenaza-$(date -u +%Y%m%dT%H%M%SZ)}"
days_ago() { date -u -d "-$1 days" +%Y-%m-%dT%H:%M:%S; }

for source_id in usgs-earthquakes emsc-earthquakes; do
    hazardcommons ingest "$source_id" --allow-inactive --pilot ecuador --start "$(days_ago "$seismic_days")" --param minmagnitude=2.5
done
hazardcommons ingest gdacs-events --allow-inactive --start "${GDACS_SINCE:-2015-01-01T00:00:00}"
hazardcommons ingest noaa-cpc-oni --allow-inactive
for source_id in open-meteo-precipitation open-meteo-river-discharge; do
    hazardcommons ingest "$source_id" --allow-inactive --start "$(days_ago "$weather_days")"
done

for source_id in usgs-earthquakes emsc-earthquakes gdacs-events noaa-cpc-oni open-meteo-precipitation open-meteo-river-discharge; do
    hazardcommons process "$source_id"
done
hazardcommons enso
hazardcommons match
hazardcommons build "$release"
hazardcommons catalog show
