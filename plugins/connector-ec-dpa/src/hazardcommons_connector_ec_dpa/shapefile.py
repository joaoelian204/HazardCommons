"""Lector mínimo de shapefiles de polígonos (tipos 5, 15 y 25) y de su tabla .dbf, solo con la biblioteca estándar.

Sigue la especificación técnica de ESRI: cabeceras big-endian y contenido little-endian. Las coordenadas Z/M se ignoran.
Los registros borrados del .dbf se devuelven vacíos para mantener la alineación con las geometrías del .shp.
"""

from __future__ import annotations

import struct
from collections.abc import Iterator
from dataclasses import dataclass

SHP_FILE_CODE = 9994
SHP_HEADER_SIZE = 100
POLYGON_TYPES = frozenset({5, 15, 25})
NULL_SHAPE = 0
DBF_FIELD_DESCRIPTOR_SIZE = 32
DBF_HEADER_TERMINATOR = 0x0D
DBF_DELETED_FLAG = 0x2A

type Ring = list[tuple[float, float]]


class ShapefileError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class DbfField:
    name: str
    length: int


def read_polygons(shp: bytes) -> Iterator[list[Ring]]:
    (file_code,) = struct.unpack(">i", shp[0:4])
    if file_code != SHP_FILE_CODE:
        raise ShapefileError("No es un archivo .shp válido (código de archivo inesperado).")
    offset = SHP_HEADER_SIZE
    while offset < len(shp):
        _record_number, content_words = struct.unpack(">ii", shp[offset : offset + 8])
        content = shp[offset + 8 : offset + 8 + content_words * 2]
        offset += 8 + content_words * 2
        (shape_type,) = struct.unpack("<i", content[0:4])
        if shape_type == NULL_SHAPE:
            yield []
            continue
        if shape_type not in POLYGON_TYPES:
            raise ShapefileError(f"Tipo de geometría no soportado: {shape_type} (se esperaban polígonos).")
        part_count, point_count = struct.unpack("<ii", content[36:44])
        part_starts = struct.unpack(f"<{part_count}i", content[44 : 44 + 4 * part_count])
        points_offset = 44 + 4 * part_count
        coordinates = struct.unpack(f"<{2 * point_count}d", content[points_offset : points_offset + 16 * point_count])
        points = list(zip(coordinates[0::2], coordinates[1::2], strict=True))
        part_ends = [*part_starts[1:], point_count]
        yield [points[start:end] for start, end in zip(part_starts, part_ends, strict=True)]


def read_dbf(dbf: bytes, encoding: str) -> Iterator[dict[str, str]]:
    record_count, header_size, record_size = struct.unpack("<IHH", dbf[4:12])
    fields: list[DbfField] = []
    offset = DBF_FIELD_DESCRIPTOR_SIZE
    while dbf[offset] != DBF_HEADER_TERMINATOR:
        name = dbf[offset : offset + 11].split(b"\0")[0].decode("ascii")
        fields.append(DbfField(name, dbf[offset + 16]))
        offset += DBF_FIELD_DESCRIPTOR_SIZE
    for index in range(record_count):
        start = header_size + index * record_size
        if dbf[start] == DBF_DELETED_FLAG:
            yield {}
            continue
        position = start + 1
        values: dict[str, str] = {}
        for field in fields:
            values[field.name] = dbf[position : position + field.length].decode(encoding, "replace").strip()
            position += field.length
        yield values
