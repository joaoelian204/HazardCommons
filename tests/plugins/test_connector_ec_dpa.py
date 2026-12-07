"""Cantones de Ecuador: shapefile sintético construido en memoria (un cuadrado y una 'U' cuyo centroide cae fuera)."""

import io
import struct
import zipfile

import pytest

from hazardcommons_connector_ec_dpa import EcuadorCantonsConnector, utm_south_to_wgs84
from hazardcommons_connector_ec_dpa.geometry import contains, polygon_area_km2, representative_point
from hazardcommons_core.domain import SourceArtifact, TerritorialUnit
from hazardcommons_core.ports import SourceSchemaError
from tests.conftest import TEST_RUN, FixedClock, make_source

SQUARE = [(500_000.0, 9_900_000.0), (500_000.0, 9_902_000.0), (502_000.0, 9_902_000.0), (502_000.0, 9_900_000.0)]
U_SHAPE = [
    (600_000.0, 9_900_000.0), (600_000.0, 9_903_000.0), (601_000.0, 9_903_000.0), (601_000.0, 9_901_000.0),
    (602_000.0, 9_901_000.0), (602_000.0, 9_903_000.0), (603_000.0, 9_903_000.0), (603_000.0, 9_900_000.0),
]  # fmt: skip
FIELDS = (("DPA_CANTON", 4), ("DPA_DESCAN", 20), ("DPA_PROVIN", 2), ("DPA_DESPRO", 30), ("DPA_ANIO", 4))
RECORDS = (
    (
        {
            "DPA_CANTON": "1322",
            "DPA_DESCAN": "SAN VICENTE",
            "DPA_PROVIN": "13",
            "DPA_DESPRO": "MANABÍ",
            "DPA_ANIO": "2024",
        },
        SQUARE,
    ),
    (
        {
            "DPA_CANTON": "9001",
            "DPA_DESCAN": "JUVAL",
            "DPA_PROVIN": "90",
            "DPA_DESPRO": "ZONA EN ESTUDIO",
            "DPA_ANIO": "2024",
        },
        U_SHAPE,
    ),
)


def _closed(ring: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return [*ring, ring[0]]


def _shp(rings: list[list[tuple[float, float]]]) -> bytes:
    body = b""
    for number, ring in enumerate(rings, start=1):
        points = _closed(ring)
        content = struct.pack("<i4d2ii", 5, 0, 0, 0, 0, 1, len(points), 0)
        content += b"".join(struct.pack("<2d", x, y) for x, y in points)
        body += struct.pack(">ii", number, len(content) // 2) + content
    header = struct.pack(">i5ii", 9994, 0, 0, 0, 0, 0, (100 + len(body)) // 2) + struct.pack(
        "<ii8d", 1000, 5, *[0.0] * 8
    )
    return header + body


def _dbf(rows: list[dict[str, str]]) -> bytes:
    record_size = 1 + sum(length for _, length in FIELDS)
    header_size = 32 + 32 * len(FIELDS) + 1
    header = struct.pack("<B3BIHH20x", 3, 26, 1, 1, len(rows), header_size, record_size)
    descriptors = b"".join(struct.pack("<11sc4xB15x", name.encode(), b"C", length) for name, length in FIELDS)
    records = b"".join(
        b" " + b"".join(row[name].encode().ljust(length)[:length] for name, length in FIELDS) for row in rows
    )
    return header + descriptors + b"\r" + records


def _zip(projection: str = 'PROJCS["WGS_1984_UTM_Zone_17S"]') -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("CANTONES.shp", _shp([ring for _, ring in RECORDS]))
        archive.writestr("CANTONES.dbf", _dbf([row for row, _ in RECORDS]))
        archive.writestr("CANTONES.prj", projection)
        archive.writestr("CANTONES.cpg", "UTF-8")
    return buffer.getvalue()


def _units(content: bytes) -> list[TerritorialUnit]:
    connector = EcuadorCantonsConnector(make_source(source_id="ec-mdg-cantons"))
    artifact = SourceArtifact.from_bytes(
        source_id="ec-mdg-cantons", url="https://x.test/c.zip", retrieved_at=FixedClock().now(), content=content
    )
    return [unit for record in connector.parse(artifact, TEST_RUN) for unit in connector.normalize(record)]


def test_equator_on_central_meridian_maps_exactly() -> None:
    latitude, longitude = utm_south_to_wgs84(500_000, 10_000_000, zone=17)
    assert (latitude, longitude) == pytest.approx((0.0, -81.0), abs=1e-9)


def test_one_degree_south_on_central_meridian() -> None:
    latitude, longitude = utm_south_to_wgs84(500_000, 10_000_000 - 110_568.0, zone=17)
    assert latitude == pytest.approx(-1.0, abs=1e-3)
    assert longitude == pytest.approx(-81.0, abs=1e-9)


def test_representative_point_is_always_inside() -> None:
    u_shape = [_closed(U_SHAPE)]
    point = representative_point(u_shape)
    assert contains(u_shape, point.x, point.y)
    assert "rejilla" in point.method
    assert polygon_area_km2(u_shape) == pytest.approx(7.0)


def test_cantons_keep_official_codes_and_flag_special_units() -> None:
    san_vicente, juval = _units(_zip())
    assert (san_vicente.unit_id, san_vicente.name, san_vicente.parent_name) == (
        "EC-canton-1322",
        "SAN VICENTE",
        "MANABÍ",
    )
    assert (san_vicente.level, juval.level) == ("canton", "unidad_especial")
    assert san_vicente.area_km2 == pytest.approx(4.0)
    assert float(san_vicente.reference_longitude) == pytest.approx(-81.0, abs=0.02)
    assert san_vicente.boundary_version == "2024"


def test_unsupported_projection_is_rejected() -> None:
    with pytest.raises(SourceSchemaError):
        _units(_zip(projection='GEOGCS["GCS_WGS_1984"]'))
