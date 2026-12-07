"""Refresh the README's Ecuador rainfall and ENSO dashboard."""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo

from hazardcommons_cli.session import boot
from hazardcommons_connector_noaa_cpc.connector import season_period
from hazardcommons_connector_open_meteo import Location, OpenMeteoDailyConnector
from hazardcommons_core.domain import SeriesObservation, SourceRecord
from hazardcommons_core.domain.sources import INGESTIBLE_STATUSES
from hazardcommons_core.ports import FetchRequest, HttpClient, RunContext, SystemClock
from hazardcommons_http_httpx import HttpxClient

ROOT = Path(__file__).resolve().parents[1]
LOCATIONS_PATH = ROOT / "config/locations/ec-cantones.json"
README_PATH = ROOT / "README.md"
OPEN_METEO_SOURCE_ID = "open-meteo-precipitation"
RAINFALL_VARIABLE = "precipitation_sum"
RONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/roni.ascii.txt"
START_YEAR = 2021
BASELINE_YEARS = tuple(range(START_YEAR, 2026))
MIN_COVERAGE = 0.95
MIN_BASELINE_YEARS = 4
MAX_RAIN_STALENESS_DAYS = 10
SECTION_START = "<!-- climate-dashboard:start -->"
SECTION_END = "<!-- climate-dashboard:end -->"
SPANISH_MONTHS = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")


@dataclass(frozen=True, slots=True)
class RainSeries:
    location: Location
    daily_mm: dict[date, float | None]
    grid_latitude: float
    grid_longitude: float


@dataclass(frozen=True, slots=True)
class RoniValue:
    season: str
    year: int
    anomaly: Decimal
    period_end: date


@dataclass(frozen=True, slots=True)
class RainfallComparison:
    name: str
    grid_latitude: float
    grid_longitude: float
    ytd_mm: float | None
    coverage: float
    baseline_mm: float | None
    baseline_years: int


@dataclass(slots=True)
class RainSeriesAccumulator:
    locations: tuple[Location, ...]
    start: date
    end: date
    daily_by_id: dict[str, dict[date, float | None]]
    grid_by_id: dict[str, tuple[float, float]]

    @classmethod
    def create(cls, locations: tuple[Location, ...], start: date, end: date) -> RainSeriesAccumulator:
        return cls(
            locations,
            start,
            end,
            {location.location_id: {} for location in locations},
            {},
        )

    def add(self, connector: OpenMeteoDailyConnector, record: SourceRecord) -> None:
        entities = tuple(connector.normalize(record))
        if len(entities) != 1 or not isinstance(entities[0], SeriesObservation):
            raise ValueError("El conector de precipitación debe normalizar cada registro a una sola serie diaria.")
        observation = entities[0]
        location_id = observation.location_id
        if location_id not in self.daily_by_id:
            raise ValueError(f"Open-Meteo devolvió un cantón no solicitado: {location_id}.")
        if observation.variable != RAINFALL_VARIABLE or observation.measurement.unit not in {None, "mm"}:
            raise ValueError(
                f"Variable o unidad de precipitación inesperada para {location_id}: "
                f"{observation.variable!r}, {observation.measurement.unit!r}."
            )
        if observation.measurement.value is not None and observation.measurement.unit != "mm":
            raise ValueError(f"Open-Meteo devolvió un valor sin unidad mm para {location_id}.")
        day = observation.period_start
        if day < self.start or day > self.end or day in self.daily_by_id[location_id]:
            raise ValueError(f"Fecha diaria duplicada o fuera del rango para {location_id}: {day}.")
        raw_value = observation.measurement.value
        amount = None if raw_value is None else float(raw_value)
        if amount is not None and (not math.isfinite(amount) or amount < 0):
            raise ValueError(f"Precipitación negativa o no finita para {location_id} en {day}.")
        try:
            attributes = observation.attributes
            grid = (float(attributes["grid_latitude"]), float(attributes["grid_longitude"]))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Open-Meteo no devolvió el centro de grilla de {location_id}.") from exc
        self.daily_by_id[location_id][day] = amount
        self.grid_by_id[location_id] = grid

    def build(self) -> tuple[RainSeries, ...]:
        series = []
        for location in self.locations:
            daily = self.daily_by_id[location.location_id]
            if not daily:
                raise ValueError(f"Open-Meteo no devolvió días para {location.location_id}.")
            try:
                grid_latitude, grid_longitude = self.grid_by_id[location.location_id]
            except KeyError as exc:
                raise ValueError(f"Open-Meteo no devolvió el centro de grilla de {location.location_id}.") from exc
            series.append(RainSeries(location, daily, grid_latitude, grid_longitude))
        return tuple(series)


def load_locations(path: Path = LOCATIONS_PATH) -> tuple[Location, ...]:
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"No se pudo leer el catálogo de cantones {path}: {exc}") from exc
    if not isinstance(rows, list) or len(rows) != 222:
        raise ValueError(
            f"Se esperaban 222 cantones en {path}; se encontraron {len(rows) if isinstance(rows, list) else 0}."
        )

    locations = tuple(Location.from_settings(row) for row in rows)
    ids = [location.location_id for location in locations]
    if len(set(ids)) != len(ids) or any(not item.startswith("canton-") for item in ids):
        raise ValueError(f"El catálogo {path} debe contener ids cantonales únicos.")
    if any(not math.isfinite(float(item.latitude)) or not math.isfinite(float(item.longitude)) for item in locations):
        raise ValueError(f"El catálogo {path} contiene coordenadas no finitas.")
    return locations


def fetch_rain_series(
    connector: OpenMeteoDailyConnector,
    locations: tuple[Location, ...],
    http: HttpClient,
    request: FetchRequest,
    run: RunContext,
) -> tuple[RainSeries, ...]:
    if request.start is None or request.end is None:
        raise ValueError("La consulta del tablero requiere fechas de inicio y fin explícitas.")
    start, end = request.start.date(), request.end.date()
    if start > end:
        raise ValueError(f"El inicio {start} es posterior al final {end}.")
    if not connector.source.may_redistribute:
        raise ValueError(f"La fuente '{connector.source.source_id}' no autoriza redistribuir los resultados.")
    if connector.source.status not in INGESTIBLE_STATUSES:
        raise ValueError(f"La fuente '{connector.source.source_id}' no está habilitada para consulta.")

    accumulator = RainSeriesAccumulator.create(locations, start, end)
    for artifact in connector.fetch(request, http, SystemClock()):
        for record in connector.parse(artifact, run):
            accumulator.add(connector, record)
    return accumulator.build()


def canton_rain_connector(
    configured_connector: OpenMeteoDailyConnector,
    locations: tuple[Location, ...],
) -> OpenMeteoDailyConnector:
    return OpenMeteoDailyConnector(configured_connector.source, RAINFALL_VARIABLE, locations)


def parse_roni(text: str) -> tuple[RoniValue, ...]:
    values: list[RoniValue] = []
    seen: set[tuple[str, int]] = set()
    for line_number, line in enumerate(text.splitlines(), start=1):
        fields = line.split()
        if not fields or fields[0].startswith("#") or fields[0].upper() == "SEAS":
            continue
        if len(fields) != 3 or fields[0] not in {
            "DJF",
            "JFM",
            "FMA",
            "MAM",
            "AMJ",
            "MJJ",
            "JJA",
            "JAS",
            "ASO",
            "SON",
            "OND",
            "NDJ",
        }:
            raise ValueError(f"Fila RONI no reconocida en la línea {line_number}: {line!r}.")
        try:
            year = int(fields[1])
            anomaly = Decimal(fields[2])
            _period_start, period_end = season_period(fields[0], year)
        except (ValueError, InvalidOperation) as exc:
            raise ValueError(f"Fila RONI inválida en la línea {line_number}: {line!r}.") from exc
        if not anomaly.is_finite():
            raise ValueError(f"Anomalía RONI no finita en la línea {line_number}.")
        key = (fields[0], year)
        if key in seen:
            raise ValueError(f"Temporada RONI duplicada: {fields[0]} {year}.")
        seen.add(key)
        values.append(RoniValue(fields[0], year, anomaly, period_end))
    if not values:
        raise ValueError("NOAA CPC no devolvió valores RONI reconocibles.")
    return tuple(sorted(values, key=lambda value: value.period_end))


def latest_common_rain_day(series: tuple[RainSeries, ...]) -> date:
    if not series:
        raise ValueError("No hay series de precipitación.")
    common_days: set[date] | None = None
    for item in series:
        available = {day for day, amount in item.daily_mm.items() if amount is not None}
        common_days = available if common_days is None else common_days.intersection(available)
    if not common_days:
        raise ValueError("No hay una fecha de precipitación válida compartida por todos los cantones.")
    return max(common_days)


def _window_end(year: int, period_days: int) -> date:
    return date(year, 1, 1) + timedelta(days=period_days - 1)


def compare_rainfall(series: tuple[RainSeries, ...], cutoff: date) -> tuple[RainfallComparison, ...]:
    current_year_start = date(cutoff.year, 1, 1)
    if cutoff.year != 2026 or cutoff < current_year_start:
        raise ValueError(f"El tablero está configurado para 2026; fecha de corte inválida: {cutoff}.")
    period_days = (cutoff - current_year_start).days + 1
    comparisons: list[RainfallComparison] = []
    for item in series:
        current_days = [item.daily_mm.get(current_year_start + timedelta(days=offset)) for offset in range(period_days)]
        valid_current = [amount for amount in current_days if amount is not None]
        coverage = len(valid_current) / period_days
        current_total = sum(valid_current) if coverage >= MIN_COVERAGE else None

        valid_baseline: dict[int, list[float | None]] = {}
        for year in BASELINE_YEARS:
            year_start = date(year, 1, 1)
            end_day = _window_end(year, period_days)
            yearly_days = [item.daily_mm.get(year_start + timedelta(days=offset)) for offset in range(period_days)]
            valid_year = [amount for amount in yearly_days if amount is not None]
            if end_day.year == year and len(valid_year) / period_days >= MIN_COVERAGE:
                valid_baseline[year] = yearly_days

        baseline_totals: list[float] = []
        if current_total is not None and len(valid_baseline) >= MIN_BASELINE_YEARS:
            common_offsets = [
                offset
                for offset, amount in enumerate(current_days)
                if amount is not None
                and all(year_values[offset] is not None for year_values in valid_baseline.values())
            ]
            coverage = len(common_offsets) / period_days
            if coverage >= MIN_COVERAGE:
                current_total = sum(
                    current_days[offset] for offset in common_offsets if current_days[offset] is not None
                )
                baseline_totals = [
                    sum(year_values[offset] for offset in common_offsets if year_values[offset] is not None)
                    for year_values in valid_baseline.values()
                ]
        baseline = sum(baseline_totals) / len(baseline_totals) if len(baseline_totals) >= MIN_BASELINE_YEARS else None
        comparisons.append(
            RainfallComparison(
                item.location.name,
                item.grid_latitude,
                item.grid_longitude,
                current_total,
                coverage,
                baseline,
                len(baseline_totals),
            )
        )
    return tuple(
        sorted(
            comparisons,
            key=lambda row: (
                row.ytd_mm is None,
                -(row.ytd_mm or 0),
                row.name.casefold(),
            ),
        )
    )


def render_dashboard(
    series: tuple[RainSeries, ...],
    roni: tuple[RoniValue, ...],
    *,
    today: date,
    generated_at: datetime,
) -> str:
    cutoff = latest_common_rain_day(series)
    if (today - cutoff).days > MAX_RAIN_STALENESS_DAYS:
        raise ValueError(
            f"El último día común de lluvia es {cutoff}, más de {MAX_RAIN_STALENESS_DAYS} días antes de {today}."
        )
    comparisons = compare_rainfall(series, cutoff)
    ranked = [row for row in comparisons if row.ytd_mm is not None]
    if not ranked:
        raise ValueError("Ningún cantón alcanza la cobertura mínima del período YTD 2026.")

    latest = roni[-1]
    recent_roni = [item for item in roni if item.year == 2026][-6:]
    first_2026 = next((item for item in roni if item.year == 2026), None)
    index_change = latest.anomaly - first_2026.anomaly if first_2026 else None
    lines = [
        f"> **Consulta completada:** {generated_at.astimezone(UTC).strftime('%Y-%m-%d %H:%M UTC')}.",
        f"> **Lluvia disponible hasta {cutoff.isoformat()}** (hora de Ecuador continental).",
        "> Son estimaciones de ERA5 en un punto de grilla cercano a la ubicación representativa del cantón,",
        "> no mediciones de estaciones, promedios areales cantonales ni alertas. Los días faltantes se excluyen y nunca se convierten en cero.",
        "",
        f"**Índice NOAA CPC RONI:** última temporada disponible **{latest.season} {latest.year}: {latest.anomaly:+.2f} °C**",
        f"(período terminado el {latest.period_end.isoformat()}).",
    ]
    if index_change is not None:
        lines.append(
            f"Variación del índice desde {first_2026.season} {first_2026.year}: {index_change:+.2f} °C; "
            "es un cambio de anomalía oceánica, no una medida de lluvia ni una predicción local."
        )
    lines += [
        "",
        "| Temporada RONI | Anomalía (°C) |",
        "|---|---:|",
        *[f"| {item.season} {item.year} | {item.anomaly:+.2f} |" for item in recent_roni],
        "",
        "Los valores recientes de RONI pueden ser revisados por NOAA CPC.",
        "Diagnóstico y pronóstico oficiales: [NOAA CPC ENSO Diagnostic Discussion](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/).",
        "La tabla muestra el índice observado; no reemplaza el diagnóstico ni las probabilidades oficiales.",
        "",
        f"**Lluvia acumulada 2026 por cantón** (1 ene–{cutoff.day:02d} "
        f"{SPANISH_MONTHS[cutoff.month - 1]}; comparación con ventanas de igual número de días):",
        "",
        "| Puesto | Cantón | Centro de grilla (lat, lon) | Lluvia 2026 (mm) | Media 2021–2025 (mm) | Diferencia (mm) | Diferencia (%) | Cobertura 2026 | Años base |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for rank, row in enumerate(ranked[:10], start=1):
        if row.ytd_mm is None:
            continue
        if row.baseline_mm is None:
            baseline_text = difference_mm = difference_pct = "—"
        else:
            difference = row.ytd_mm - row.baseline_mm
            baseline_text = f"{row.baseline_mm:.1f}"
            difference_mm = f"{difference:+.1f}"
            difference_pct = f"{difference / row.baseline_mm * 100:+.1f}%" if row.baseline_mm >= 1 else "—"
        lines.append(
            f"| {rank} | {row.name} | {row.grid_latitude:.3f}, {row.grid_longitude:.3f} | "
            f"{row.ytd_mm:.1f} | {baseline_text} | {difference_mm} | {difference_pct} "
            f"| {row.coverage:.1%} | {row.baseline_years}/5 |"
        )
    lines += [
        "",
        f"*La media base usa hasta cinco períodos anuales de igual duración (2021–2025), y se muestra solo con al menos "
        f"{MIN_BASELINE_YEARS} años y {MIN_COVERAGE:.0%} de cobertura por período. En años bisiestos se alinea por día "
        "del año; no es una normal climática 1991–2020. Se ordenan los 10 acumulados más altos con cobertura suficiente.*",
        "",
        "*Fuentes: [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), "
        "[ERA5/Copernicus](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels), "
        f"[NOAA CPC RONI](<{RONI_URL}>). Datos Open-Meteo bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); "
        "atribución a Open-Meteo y Copernicus. HazardCommons transforma los valores en acumulados y comparaciones "
        "estadísticas; no es un producto oficial. ERA5 tiene una grilla aproximada de 25 km, por lo que varios cantones "
        "pueden compartir celda.*",
    ]
    return "\n".join(lines)


def replace_dashboard_section(readme: str, dashboard: str) -> str:
    if readme.count(SECTION_START) != 1 or readme.count(SECTION_END) != 1:
        raise ValueError("README debe contener exactamente un marcador de inicio y uno de fin del tablero.")
    start = readme.index(SECTION_START)
    end = readme.index(SECTION_END)
    if start >= end:
        raise ValueError("Los marcadores del tablero en README están desordenados.")
    content_start = start + len(SECTION_START)
    return readme[:content_start] + "\n" + dashboard.rstrip() + "\n" + readme[end:]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", type=Path, default=README_PATH)
    args = parser.parse_args()

    today = datetime.now(ZoneInfo("America/Guayaquil")).date()
    kernel, run = boot(ROOT / "hazardcommons.toml")
    configured_connector = kernel.registry.connector(OPEN_METEO_SOURCE_ID)
    if not isinstance(configured_connector, OpenMeteoDailyConnector):
        raise TypeError(f"El conector de '{OPEN_METEO_SOURCE_ID}' no es OpenMeteoDailyConnector.")
    http = HttpxClient(
        user_agent="HazardCommons-climate-dashboard/1.0",
        timeout_seconds=30,
        max_retries=3,
        max_response_bytes=20_000_000,
    )
    try:
        locations = load_locations()
        connector = canton_rain_connector(configured_connector, locations)
        rain_request = FetchRequest(
            start=datetime.combine(date(START_YEAR, 1, 1), datetime.min.time(), UTC),
            end=datetime.combine(today, datetime.min.time(), UTC),
            params={"models": "era5", "timezone": "America/Guayaquil"},
        )
        rain = fetch_rain_series(connector, locations, http, rain_request, run)
        roni_response = http.get(RONI_URL)
        roni = parse_roni(roni_response.content.decode("ascii"))
    finally:
        http.close()

    if (today - roni[-1].period_end).days > 120:
        raise ValueError(f"RONI está desactualizado: última temporada termina {roni[-1].period_end}.")
    generated_at = datetime.now(UTC)
    readme = args.readme.read_text(encoding="utf-8")
    updated_readme = replace_dashboard_section(
        readme,
        render_dashboard(rain, roni, today=today, generated_at=generated_at),
    )
    if updated_readme != readme:
        args.readme.write_text(updated_readme, encoding="utf-8")
    print(f"Tablero actualizado: {args.readme}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
