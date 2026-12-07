from datetime import UTC, date, datetime

import pytest

from hazardcommons_connector_sngr import SngrSituationReportsConnector
from hazardcommons_connector_sngr.territories import TerritorialScope, classify_territory
from hazardcommons_connector_sngr.titles import parse_title
from hazardcommons_core.domain import DocumentQualityFlag, SituationReport, SourceArtifact
from hazardcommons_core.ports import FetchRequest, SourceSchemaError
from tests.conftest import FIXTURES, TEST_RUN, FakeHttp, FixedClock, make_source

FIXTURE_BYTES = (FIXTURES / "sngr" / "posts.json").read_bytes()


def _connector() -> SngrSituationReportsConnector:
    return SngrSituationReportsConnector(make_source(source_id="sngr-situation-reports"), ("SITREP",))


def _reports(content: bytes = FIXTURE_BYTES) -> dict[str, SituationReport]:
    connector = _connector()
    artifact = SourceArtifact.from_bytes(
        source_id="sngr-situation-reports",
        url="https://sngr.test/wp-json/wp/v2/posts",
        retrieved_at=FixedClock().now(),
        content=content,
    )
    return {
        entity.title: entity for record in connector.parse(artifact, TEST_RUN) for entity in connector.normalize(record)
    }


@pytest.mark.parametrize(
    ("label", "number", "territory", "start", "end"),
    [
        (
            "Informe de Situación No. 02 San Vicente-Manabi– Desde el 05/12/2026 al 06/12/2026",
            2,
            "San Vicente-Manabi",
            date(2026, 12, 5),
            date(2026, 12, 6),
        ),
        (
            "SITREP Nacional No. 129– 29/08/2026 al 05/12/2026- 19h00",
            129,
            "Nacional",
            date(2026, 8, 29),
            date(2026, 12, 5),
        ),
        ("Informe de Situación No. 11 Prov. Carchi – 08/09/2026", 11, "Prov. Carchi", None, date(2026, 9, 8)),
        ("Infografía No. 71", 71, None, None, None),
    ],
)
def test_titles_are_read_without_guessing(
    label: str, number: int, territory: str | None, start: date | None, end: date | None
) -> None:
    title = parse_title(label)
    assert (title.report_number, title.territory, title.period_start, title.period_end) == (
        number,
        territory,
        start,
        end,
    )


@pytest.mark.parametrize(
    ("territory", "province", "scope"),
    [
        ("GUAYAS", "Guayas", TerritorialScope.PROVINCIAL),
        ("Prov. Imbabura", "Imbabura", TerritorialScope.PROVINCIAL),
        ("San Vicente-Manabi", "Manabí", TerritorialScope.LOCAL),
        ("Santo Domingo", "Santo Domingo de los Tsáchilas", TerritorialScope.PROVINCIAL),
        ("Nacional", None, TerritorialScope.NATIONAL),
        (None, None, TerritorialScope.UNKNOWN),
    ],
)
def test_territories_are_normalized_to_ecuador_provinces(
    territory: str | None, province: str | None, scope: TerritorialScope
) -> None:
    assert classify_territory(territory) == (province, scope)


def test_only_report_documents_are_indexed_with_their_post_context() -> None:
    reports = _reports()
    assert len(reports) == 6
    assert "Comunicado de prensa" not in reports
    national = reports["SITREP Nacional No. 129– 29/08/2026 al 05/12/2026- 19h00"]
    assert (national.territorial_scope, national.document_format) == ("nacional", "pdf")
    assert national.published_at == datetime(2026, 12, 5, 20, 30, 25, tzinfo=UTC)


def test_source_inconsistencies_are_flagged_not_corrected() -> None:
    reports = _reports()
    san_vicente_2 = reports["Informe de Situación No. 02 San Vicente-Manabi– Desde el 05/12/2026 al 06/12/2026"]
    assert san_vicente_2.document_url.endswith("Informe-No-01-Canton-San-Vicente.pdf")
    assert set(san_vicente_2.quality_flags) == {
        DocumentQualityFlag.SHARED_DOCUMENT,
        DocumentQualityFlag.NUMBER_MISMATCH,
    }
    santo_domingo = reports["Informe de Situación No. 14 Santo Domingo– Desde el 29/08/2026 al 24/11/2026"]
    assert DocumentQualityFlag.TERRITORY_MISMATCH in santo_domingo.quality_flags
    assert reports["Infografía No. 71"].quality_flags == (DocumentQualityFlag.PERIOD_NOT_PARSED,)


def test_fetch_stops_when_a_page_is_not_full() -> None:
    http = FakeHttp(FIXTURE_BYTES)
    artifacts = list(_connector().fetch(FetchRequest(), http, FixedClock()))
    assert len(artifacts) == 1
    assert artifacts[0].request_params["search"] == "SITREP"
    assert artifacts[0].request_params["modified_after"] == "2025-09-03T00:00:00"


def test_unexpected_payload_is_reported() -> None:
    with pytest.raises(SourceSchemaError):
        _reports(b'{"code": "rest_no_route"}')
