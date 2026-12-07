"""Conversión UTM (hemisferio sur) a latitud/longitud WGS84 con las series de Snyder (USGS Professional Paper 1395).

Precisión submétrica cerca del meridiano central; se degrada lejos de él (por ejemplo, Galápagos expresado en zona 17),
lo que es aceptable para un punto representativo de cantón, no para mediciones de distancia.
"""

from __future__ import annotations

from math import cos, degrees, sin, sqrt, tan

WGS84_SEMI_MAJOR_AXIS = 6_378_137.0
WGS84_FLATTENING = 1 / 298.257223563
UTM_SCALE_FACTOR = 0.9996
UTM_FALSE_EASTING = 500_000.0
UTM_SOUTH_FALSE_NORTHING = 10_000_000.0


def central_meridian(zone: int) -> float:
    return zone * 6 - 183


def utm_south_to_wgs84(easting: float, northing: float, zone: int) -> tuple[float, float]:
    e2 = WGS84_FLATTENING * (2 - WGS84_FLATTENING)
    ep2 = e2 / (1 - e2)
    e1 = (1 - sqrt(1 - e2)) / (1 + sqrt(1 - e2))
    a = WGS84_SEMI_MAJOR_AXIS

    meridional_arc = (northing - UTM_SOUTH_FALSE_NORTHING) / UTM_SCALE_FACTOR
    mu = meridional_arc / (a * (1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256))
    footprint_latitude = (
        mu
        + (3 * e1 / 2 - 27 * e1**3 / 32) * sin(2 * mu)
        + (21 * e1**2 / 16 - 55 * e1**4 / 32) * sin(4 * mu)
        + (151 * e1**3 / 96) * sin(6 * mu)
        + (1097 * e1**4 / 512) * sin(8 * mu)
    )

    sin_phi, cos_phi, tan_phi = sin(footprint_latitude), cos(footprint_latitude), tan(footprint_latitude)
    n1 = a / sqrt(1 - e2 * sin_phi**2)
    t1 = tan_phi**2
    c1 = ep2 * cos_phi**2
    r1 = a * (1 - e2) / (1 - e2 * sin_phi**2) ** 1.5
    d = (easting - UTM_FALSE_EASTING) / (n1 * UTM_SCALE_FACTOR)

    latitude = footprint_latitude - (n1 * tan_phi / r1) * (
        d**2 / 2
        - (5 + 3 * t1 + 10 * c1 - 4 * c1**2 - 9 * ep2) * d**4 / 24
        + (61 + 90 * t1 + 298 * c1 + 45 * t1**2 - 252 * ep2 - 3 * c1**2) * d**6 / 720
    )
    longitude_offset = (
        d - (1 + 2 * t1 + c1) * d**3 / 6 + (5 - 2 * c1 + 28 * t1 - 3 * c1**2 + 8 * ep2 + 24 * t1**2) * d**5 / 120
    ) / cos_phi
    return degrees(latitude), central_meridian(zone) + degrees(longitude_offset)
