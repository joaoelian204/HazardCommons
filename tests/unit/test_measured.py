import pytest

from hazardcommons_core.domain import ImpactRecord, Measured, ValueStatus


def test_zero_is_a_known_value_not_unknown() -> None:
    zero = Measured(0, ValueStatus.REPORTED)
    assert zero.is_known
    assert zero.value == 0


def test_unknown_has_no_value() -> None:
    assert not Measured.unknown().is_known


@pytest.mark.parametrize("status", [ValueStatus.OBSERVED, ValueStatus.REPORTED, ValueStatus.DERIVED])
def test_null_cannot_claim_to_be_observed(status: ValueStatus) -> None:
    with pytest.raises(ValueError):
        Measured(None, status)


def test_zero_cannot_be_marked_unknown() -> None:
    with pytest.raises(ValueError):
        Measured(0, ValueStatus.UNKNOWN)


def test_impact_measures_start_unknown_never_zero() -> None:
    record = ImpactRecord(impact_id="i1", source_record_key="k1", country_iso3="ECU", geographic_scope_type="national")
    assert record.deaths_total.status is ValueStatus.UNKNOWN
    assert record.deaths_total.value is None
