#!/usr/bin/env bash
# Piloto multiamenaza nacional de Ecuador: informes oficiales de la SNGR (24 provincias), lluvia y caudal por cantón
# (Open-Meteo, 222 cantones + ciudades), El Niño/La Niña (NOAA ONI), sismos (USGS + EMSC) y desastres (GDACS).
# La cartografía de cantones se procesa si falta; REFRESH_CANTONS=1 la vuelve a descargar y regenera config/locations.
set -euo pipefail

seismic_days="${SEISMIC_DAYS:-30}"
weather_days="${WEATHER_DAYS:-90}"
release="${RELEASE:-ecuador-multiamenaza-$(date -u +%Y%m%dT%H%M%SZ)}"
days_ago() { date -u -d "-$1 days" +%Y-%m-%dT%H:%M:%S; }

if [[ "${REFRESH_CANTONS:-0}" == "1" ]] || ! hazardcommons query "SELECT 1 FROM territorial_units LIMIT 1" >/dev/null 2>&1; then
    hazardcommons ingest ec-mdg-cantons --allow-inactive
    hazardcommons process ec-mdg-cantons
fi
if [[ "${REFRESH_CANTONS:-0}" == "1" ]]; then
    hazardcommons locations export
fi
hazardcommons ingest sngr-situation-reports --allow-inactive --start "$(days_ago "${SNGR_DAYS:-120}")"

for source_id in usgs-earthquakes emsc-earthquakes; do
    hazardcommons ingest "$source_id" --allow-inactive --pilot ecuador --start "$(days_ago "$seismic_days")" --param minmagnitude=2.5
done
hazardcommons ingest gdacs-events --allow-inactive --start "${GDACS_SINCE:-2015-01-01T00:00:00}"
hazardcommons ingest noaa-cpc-oni --allow-inactive
for source_id in open-meteo-precipitation open-meteo-river-discharge; do
    hazardcommons ingest "$source_id" --allow-inactive --start "$(days_ago "$weather_days")"
done

for source_id in sngr-situation-reports usgs-earthquakes emsc-earthquakes gdacs-events noaa-cpc-oni open-meteo-precipitation open-meteo-river-discharge; do
    hazardcommons process "$source_id"
done
hazardcommons figures extract --since "$(days_ago "${FIGURES_DAYS:-30}")" --limit "${FIGURES_LIMIT:-40}"
hazardcommons enso
hazardcommons match
hazardcommons build "$release"
hazardcommons catalog show
