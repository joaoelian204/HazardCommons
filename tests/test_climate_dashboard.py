import json
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from urllib.parse import urlencode

import pytest

from hazardcommons_connector_open_meteo import OpenMeteoDailyConnector
from hazardcommons_core.ports import FetchRequest, HttpResponse, RunContext
from scripts.climate_dashboard import (
    Location,
    RainSeries,
    _window_end,
    canton_rain_connector,
    compare_rainfall,
    fetch_rain_series,
    parse_roni,
    render_dashboard,
    replace_dashboard_section,
)
from tests.conftest import make_source


def _series(name: str, amounts: dict[date, float | None]) -> RainSeries:
    location = Location("canton-0101", name, "-2.0", "-79.0")
    return RainSeries(location, amounts, -2.0, -79.0)


class OpenMeteoFixture:
    def __init__(self, value: int | None = 0, unit: str | None = "mm") -> None:
        self.calls = []
        self.value = value
        self.unit = unit

    def get(self, url: str, *, params: dict[str, str], headers: object = None) -> HttpResponse:
        self.calls.append(params)
        payload = {
            "latitude": -2.0,
            "longitude": -79.0,
            "daily_units": {} if self.unit is None else {"precipitation_sum": self.unit},
            "daily": {"time": ["2026-01-01"], "precipitation_sum": [self.value]},
        }
        return HttpResponse(
            url=f"{url}?{urlencode(params)}",
            status=200,
            content=json.dumps(payload).encode(),
            media_type="application/json",
        )


def test_parse_roni_skips_header_and_orders_seasons() -> None:
    values = parse_roni("SEAS YR ANOM\nSON 2026 2.15\nDJF 2026 -0.91\n")

    assert [(item.season, item.year, item.anomaly) for item in values] == [
        ("DJF", 2026, Decimal("-0.91")),
        ("SON", 2026, Decimal("2.15")),
    ]


def test_parse_roni_rejects_malformed_and_duplicate_rows() -> None:
    with pytest.raises(ValueError, match="no reconocida"):
        parse_roni("SON 2026 invalid extra")
    with pytest.raises(ValueError, match="duplicada"):
        parse_roni("DJF 2026 0.1\nDJF 2026 0.2")


def test_fetch_rain_series_reuses_configured_connector_and_preserves_zeros() -> None:
    locations = (Location("canton-0101", "Cuenca", "-2.0", "-79.0"),)
    connector = OpenMeteoDailyConnector(
        make_source(source_id="open-meteo-precipitation"), "precipitation_sum", locations
    )
    http = OpenMeteoFixture()

    request = FetchRequest(
        start=datetime(2026, 1, 1, tzinfo=UTC),
        end=datetime(2026, 1, 1, tzinfo=UTC),
        params={"models": "era5", "timezone": "America/Guayaquil"},
    )
    series = fetch_rain_series(connector, locations, http, request, RunContext("test", "1"))

    assert len(http.calls) == 1
    assert http.calls[0]["models"] == "era5"
    assert http.calls[0]["timezone"] == "America/Guayaquil"
    assert len(series) == 1
    assert series[0].daily_mm == {date(2026, 1, 1): 0.0}


def test_fetch_rain_series_preserves_missing_value_without_unit() -> None:
    locations = (Location("canton-0101", "Cuenca", "-2.0", "-79.0"),)
    connector = OpenMeteoDailyConnector(
        make_source(source_id="open-meteo-precipitation"), "precipitation_sum", locations
    )
    request = FetchRequest(
        start=datetime(2026, 1, 1, tzinfo=UTC),
        end=datetime(2026, 1, 1, tzinfo=UTC),
        params={"models": "era5", "timezone": "America/Guayaquil"},
    )

    series = fetch_rain_series(
        connector,
        locations,
        OpenMeteoFixture(value=None, unit=None),
        request,
        RunContext("test", "1"),
    )

    assert series[0].daily_mm == {date(2026, 1, 1): None}


def test_dashboard_connector_excludes_configured_pilot_cities() -> None:
    cantons = (Location("canton-0101", "Cuenca", "-2.0", "-79.0"),)
    pilot_city = Location("quito", "Quito", "-0.2", "-78.5")
    configured = OpenMeteoDailyConnector(
        make_source(source_id="open-meteo-precipitation"),
        "precipitation_sum",
        (*cantons, pilot_city),
    )

    dashboard = canton_rain_connector(configured, cantons)
    http = OpenMeteoFixture()
    request = FetchRequest(
        start=datetime(2026, 1, 1, tzinfo=UTC),
        end=datetime(2026, 1, 1, tzinfo=UTC),
        params={"models": "era5", "timezone": "America/Guayaquil"},
    )

    series = fetch_rain_series(dashboard, cantons, http, request, RunContext("test", "1"))

    assert len(series) == 1
    assert http.calls[0]["latitude"] == "-2.0"
    assert http.calls[0]["longitude"] == "-79.0"


def test_compare_rainfall_uses_equal_day_count_and_prior_mean() -> None:
    amounts: dict[date, float | None] = {}
    for year in range(2021, 2027):
        amounts[date(year, 1, 1)] = 10.0 if year == 2026 else float(year - 2020)
        amounts[date(year, 1, 2)] = 20.0 if year == 2026 else float((year - 2020) * 2)
        amounts[date(year, 1, 3)] = 30.0 if year == 2026 else float((year - 2020) * 3)
    (summary,) = compare_rainfall((_series("Test", amounts),), date(2026, 1, 3))

    assert summary.ytd_mm == 60.0
    assert summary.grid_latitude == -2.0
    assert summary.coverage == 1
    assert summary.baseline_years == 5
    assert summary.baseline_mm == pytest.approx(18.0)


def test_compare_rainfall_does_not_turn_missing_values_into_zero() -> None:
    amounts = {
        date(2026, 1, 1): None,
        date(2026, 1, 2): 5.0,
        **{date(year, month, day): 2.0 for year in range(2021, 2026) for month, day in ((1, 1), (1, 2))},
    }

    (summary,) = compare_rainfall((_series("Test", amounts),), date(2026, 1, 2))

    assert summary.ytd_mm is None
    assert summary.coverage == 0.5


def test_baseline_and_current_totals_use_common_valid_days() -> None:
    amounts: dict[date, float | None] = {}
    for offset in range(100):
        amounts[date(2026, 1, 1) + timedelta(days=offset)] = 1.0
        for year in range(2021, 2026):
            day = date(year, 1, 1) + timedelta(days=offset)
            amounts[day] = None if year == 2025 and offset == 99 else 2.0

    (summary,) = compare_rainfall((_series("Test", amounts),), date(2026, 4, 10))

    assert summary.coverage == 0.99
    assert summary.ytd_mm == 99.0
    assert summary.baseline_mm == 198.0
    assert summary.baseline_years == 5


def test_comparison_window_keeps_equal_day_count_in_leap_years() -> None:
    assert _window_end(2024, 336) == date(2024, 12, 1)
    assert _window_end(2026, 336) == date(2026, 12, 2)


def test_replace_dashboard_section_requires_one_ordered_pair() -> None:
    readme = "before\n<!-- climate-dashboard:start -->\nold\n<!-- climate-dashboard:end -->\nafter\n"

    assert replace_dashboard_section(readme, "new") == (
        "before\n<!-- climate-dashboard:start -->\nnew\n<!-- climate-dashboard:end -->\nafter\n"
    )
    with pytest.raises(ValueError, match="exactamente un"):
        replace_dashboard_section(readme + "<!-- climate-dashboard:start -->", "new")
    with pytest.raises(ValueError, match="desordenados"):
        replace_dashboard_section(
            "<!-- climate-dashboard:end -->\n<!-- climate-dashboard:start -->",
            "new",
        )


def test_render_dashboard_mentions_sources_and_limits() -> None:
    series = (
        _series(
            "Cantón de prueba",
            {
                date(2026, 1, 1): 4.0,
                date(2026, 1, 2): 6.0,
                **{date(year, month, day): 2.0 for year in range(2021, 2026) for month, day in ((1, 1), (1, 2))},
            },
        ),
    )
    roni = parse_roni("SEAS YR ANOM\nDJF 2026 -0.91\nSON 2026 2.15")
    dashboard = render_dashboard(
        series,
        roni,
        today=date(2026, 1, 3),
        generated_at=datetime(2026, 1, 3, 12, 30, tzinfo=UTC),
    )

    assert "Consulta completada:** 2026-01-03 12:30 UTC" in dashboard
    assert "ERA5" in dashboard
    assert "CC BY 4.0" in dashboard
    assert "no mediciones de estaciones" in dashboard
    assert "Variación del índice" in dashboard
