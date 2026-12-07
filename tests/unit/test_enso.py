from datetime import date

from hazardcommons_core.application import EnsoRule, classify_enso
from hazardcommons_core.application.enso import OniSeason


def _seasons(*anomalies: float) -> list[OniSeason]:
    return [
        OniSeason(f"S{index}", date(2000 + index, 1, 1), date(2000 + index, 3, 31), anomaly)
        for index, anomaly in enumerate(anomalies)
    ]


def _phases(*anomalies: float) -> list[tuple[str, str]]:
    return [(row["phase"], row["is_provisional"]) for row in classify_enso(_seasons(*anomalies), EnsoRule())]


def test_five_warm_seasons_make_an_el_nino_episode() -> None:
    assert _phases(0.0, 0.5, 0.8, 1.1, 0.9, 0.6, 0.1) == [
        ("neutral", "false"),
        *[("el_nino", "false")] * 5,
        ("neutral", "false"),
    ]


def test_four_warm_seasons_in_the_past_are_not_an_episode() -> None:
    assert {phase for phase, _ in _phases(0.6, 0.7, 0.8, 0.9, 0.2)} == {"neutral"}


def test_open_run_at_series_end_is_provisional() -> None:
    assert _phases(0.0, -0.6, -0.9) == [("neutral", "false"), ("la_nina", "true"), ("la_nina", "true")]


def test_strength_follows_common_convention_and_is_labelled_derived() -> None:
    rows = classify_enso(_seasons(0.5, 1.0, 1.5, 2.0, 2.7), EnsoRule())
    assert [row["strength"] for row in rows] == ["weak", "moderate", "strong", "very_strong", "very_strong"]
    assert {row["value_status"] for row in rows} == {"derived"}
    assert "no oficial de NOAA" in rows[0]["method"]


def test_rule_is_configurable() -> None:
    rows = classify_enso(_seasons(0.6, 0.6, 0.6), EnsoRule(threshold=0.5, minimum_consecutive_seasons=3))
    assert {(row["phase"], row["is_provisional"]) for row in rows} == {("el_nino", "false")}
