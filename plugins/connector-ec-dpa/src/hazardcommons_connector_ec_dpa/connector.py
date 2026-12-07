"""Conector de la Organización Territorial Cantonal (Ministerio de Gobierno, datos abiertos de Ecuador, CC-BY).

Descarga el ZIP oficial con el shapefile (UTM 17 Sur), lee cada cantón con su código DPA y calcula, como valores
derivados, el área y un punto representativo dentro del polígono convertido a WGS84. Ese punto es el que usan las
series por cantón (lluvia, caudal). Los atributos oficiales se conservan tal cual; las unidades fuera de las 24
provincias (zonas en estudio, islas sin asignar) se marcan como `unidad_especial`.
"""

from __future__ import annotations

import io
import zipfile
from collections.abc import Iterator
from decimal import Decimal

from hazardcommons_connector_ec_dpa.geometry import polygon_area_km2, representative_point
from hazardcommons_connector_ec_dpa.projection import utm_south_to_wgs84
from hazardcommons_connector_ec_dpa.shapefile import read_dbf, read_polygons
from hazardcommons_core.domain import (
    NormalizedEntity,
    Provenance,
    Source,
    SourceArtifact,
    SourceRecord,
    TerritorialUnit,
)
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, RunContext, SourceSchemaError

EXPECTED_PROJECTION = "WGS_1984_UTM_Zone_17S"
UTM_ZONE = 17
COORDINATE_DECIMALS = 5
OFFICIAL_PROVINCE_CODES = frozenset(f"{number:02d}" for number in range(1, 25))


def _member(archive: zipfile.ZipFile, suffix: str) -> bytes:
    matches = [name for name in archive.namelist() if name.lower().endswith(suffix)]
    if len(matches) != 1:
        raise SourceSchemaError(f"El ZIP debe contener exactamente un archivo '{suffix}'; tiene {len(matches)}.")
    return archive.read(matches[0])


class EcuadorCantonsConnector:
    def __init__(self, source: Source) -> None:
        if not source.access_url:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene access_url configurada.")
        self._source = source

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        response = http.get(self._source.access_url or "")
        yield SourceArtifact.from_bytes(
            source_id=self._source.source_id,
            url=response.url,
            retrieved_at=clock.now(),
            content=response.content,
            media_type=response.media_type,
            http_status=response.status,
        )

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]:
        try:
            archive = zipfile.ZipFile(io.BytesIO(artifact.content))
        except zipfile.BadZipFile as error:
            raise SourceSchemaError(f"El artefacto de cantones no es un ZIP válido: {error}") from error
        projection = _member(archive, ".prj").decode("utf-8", "replace")
        if EXPECTED_PROJECTION not in projection:
            raise SourceSchemaError(f"Proyección no soportada (se esperaba {EXPECTED_PROJECTION}): {projection[:80]}")
        encoding = _member(archive, ".cpg").decode().strip() or "utf-8"

        attributes = read_dbf(_member(archive, ".dbf"), encoding)
        polygons = read_polygons(_member(archive, ".shp"))
        for official, rings in zip(attributes, polygons, strict=True):
            if not rings or not official:
                continue
            point = representative_point(rings)
            latitude, longitude = utm_south_to_wgs84(point.x, point.y, UTM_ZONE)
            record_id = official["DPA_CANTON"]
            yield SourceRecord(
                source_record_key=f"{self._source.source_id}:{record_id}",
                source_id=self._source.source_id,
                source_record_id=record_id,
                payload={
                    "official": official,
                    "derived": {
                        "reference_latitude": round(latitude, COORDINATE_DECIMALS),
                        "reference_longitude": round(longitude, COORDINATE_DECIMALS),
                        "reference_point_method": f"{point.method}; UTM {UTM_ZONE}S a WGS84",
                        "area_km2": round(polygon_area_km2(rings), 2),
                    },
                },
                provenance=Provenance(
                    source_id=self._source.source_id,
                    source_record_id=record_id,
                    retrieved_at=artifact.retrieved_at,
                    pipeline_version=run.pipeline_version,
                    schema_version=run.schema_version,
                    source_record_url=artifact.url,
                    source_dataset=self._source.dataset_name,
                    source_version=official.get("DPA_ANIO"),
                    source_file_sha256=artifact.sha256,
                    license_id=self._source.license_id,
                ),
            )

    def normalize(self, record: SourceRecord) -> Iterator[NormalizedEntity]:
        official, derived = record.payload["official"], record.payload["derived"]
        belongs_to_province = official.get("DPA_PROVIN") in OFFICIAL_PROVINCE_CODES
        yield TerritorialUnit(
            unit_id=f"EC-canton-{official['DPA_CANTON']}",
            code=official["DPA_CANTON"],
            name=official["DPA_DESCAN"],
            level="canton" if belongs_to_province else "unidad_especial",
            parent_code=official.get("DPA_PROVIN") or None,
            parent_name=official.get("DPA_DESPRO") or None,
            reference_latitude=Decimal(str(derived["reference_latitude"])),
            reference_longitude=Decimal(str(derived["reference_longitude"])),
            reference_point_method=derived["reference_point_method"],
            boundary_version=official.get("DPA_ANIO") or None,
            area_km2=derived["area_km2"],
        )
