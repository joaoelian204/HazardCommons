"""Geometría plana sobre coordenadas proyectadas (metros): área, centroide y un punto garantizado dentro del polígono.

El punto representativo es el centroide del anillo exterior mayor si cae dentro del polígono (regla par-impar sobre
todos los anillos, que respeta los huecos). Si no, se busca en una rejilla sobre ese anillo el punto interior más cercano
al centroide. Así cantones irregulares o con islas siempre tienen un punto que les pertenece.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import dist

from hazardcommons_connector_ec_dpa.shapefile import Ring

GRID_STEPS = 25
SQUARE_METERS_PER_KM2 = 1_000_000


@dataclass(frozen=True, slots=True)
class RepresentativePoint:
    x: float
    y: float
    method: str


def signed_area(ring: Ring) -> float:
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1], strict=True)) / 2


def ring_centroid(ring: Ring) -> tuple[float, float]:
    area = signed_area(ring)
    if area == 0:
        return sum(x for x, _ in ring) / len(ring), sum(y for _, y in ring) / len(ring)
    pairs = zip(ring, ring[1:] + ring[:1], strict=True)
    cross_terms = [((x1, y1), (x2, y2), x1 * y2 - x2 * y1) for (x1, y1), (x2, y2) in pairs]
    centroid_x = sum((x1 + x2) * cross for (x1, _), (x2, _), cross in cross_terms) / (6 * area)
    centroid_y = sum((y1 + y2) * cross for (_, y1), (_, y2), cross in cross_terms) / (6 * area)
    return centroid_x, centroid_y


def polygon_area_km2(rings: list[Ring]) -> float:
    return abs(sum(signed_area(ring) for ring in rings)) / SQUARE_METERS_PER_KM2


def contains(rings: list[Ring], x: float, y: float) -> bool:
    inside = False
    for ring in rings:
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1], strict=True):
            crosses_ray = (y1 > y) != (y2 > y)
            if crosses_ray and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def representative_point(rings: list[Ring]) -> RepresentativePoint:
    largest_ring = max(rings, key=lambda ring: abs(signed_area(ring)))
    centroid = ring_centroid(largest_ring)
    if contains(rings, *centroid):
        return RepresentativePoint(*centroid, "centroide del anillo exterior mayor")

    xs, ys = [x for x, _ in largest_ring], [y for _, y in largest_ring]
    step_x, step_y = (max(xs) - min(xs)) / GRID_STEPS, (max(ys) - min(ys)) / GRID_STEPS
    interior_candidates = [
        (min(xs) + (column + 0.5) * step_x, min(ys) + (row + 0.5) * step_y)
        for row in range(GRID_STEPS)
        for column in range(GRID_STEPS)
        if contains(rings, min(xs) + (column + 0.5) * step_x, min(ys) + (row + 0.5) * step_y)
    ]
    if not interior_candidates:
        return RepresentativePoint(*centroid, "centroide del anillo exterior mayor (sin punto interior en la rejilla)")
    closest = min(interior_candidates, key=lambda candidate: dist(candidate, centroid))
    return RepresentativePoint(*closest, f"punto interior más cercano al centroide (rejilla {GRID_STEPS}x{GRID_STEPS})")
