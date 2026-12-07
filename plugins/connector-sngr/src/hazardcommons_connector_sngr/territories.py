"""Normalización del territorio de un título de la SNGR a una de las 24 provincias de Ecuador y a su alcance.

El texto original del título se conserva aparte; esta normalización solo agrupa variantes ("GUAYAS", "Prov. Guayas")
y distingue informes nacionales, provinciales y locales (cantón o parroquia dentro de una provincia).
"""

from __future__ import annotations

from enum import StrEnum

from hazardcommons_connector_sngr.titles import slug

ECUADOR_PROVINCES = (
    "Azuay", "Bolívar", "Cañar", "Carchi", "Chimborazo", "Cotopaxi", "El Oro", "Esmeraldas", "Galápagos", "Guayas",
    "Imbabura", "Loja", "Los Ríos", "Manabí", "Morona Santiago", "Napo", "Orellana", "Pastaza", "Pichincha",
    "Santa Elena", "Santo Domingo de los Tsáchilas", "Sucumbíos", "Tungurahua", "Zamora Chinchipe",
)  # fmt: skip
PROVINCE_ALIASES = {
    "santo-domingo": "Santo Domingo de los Tsáchilas",
    "morona": "Morona Santiago",
    "zamora": "Zamora Chinchipe",
}
NATIONAL = "nacional"
PROVINCE_PREFIXES = ("provincia-de-", "provincia-", "prov-")


class TerritorialScope(StrEnum):
    NATIONAL = "nacional"
    PROVINCIAL = "provincial"
    LOCAL = "local"
    UNKNOWN = "desconocido"


_PROVINCE_BY_SLUG = {slug(name): name for name in ECUADOR_PROVINCES} | PROVINCE_ALIASES


def _without_prefix(territory_slug: str) -> str:
    for prefix in PROVINCE_PREFIXES:
        territory_slug = territory_slug.removeprefix(prefix)
    return territory_slug


def classify_territory(territory: str | None) -> tuple[str | None, TerritorialScope]:
    if not territory:
        return None, TerritorialScope.UNKNOWN
    territory_slug = _without_prefix(slug(territory))
    if territory_slug.startswith(NATIONAL):
        return None, TerritorialScope.NATIONAL
    if territory_slug in _PROVINCE_BY_SLUG:
        return _PROVINCE_BY_SLUG[territory_slug], TerritorialScope.PROVINCIAL
    matches = [name for key, name in _PROVINCE_BY_SLUG.items() if key in territory_slug]
    if matches:
        return max(matches, key=len), TerritorialScope.LOCAL
    return None, TerritorialScope.UNKNOWN
