"""
Geolocation utility functions.

Provides the Haversine formula for calculating great-circle distances
between two points on Earth, and a bounding box helper for efficient
database pre-filtering.
"""

import math


# Earth's mean radius in kilometers
EARTH_RADIUS_KM = 6371.0


def haversine_distance(
    lat1: float, lon1: float, lat2: float, lon2: float
) -> float:
    """
    Calculate the great-circle distance between two points on Earth
    using the Haversine formula.

    Args:
        lat1: Latitude of the first point in decimal degrees.
        lon1: Longitude of the first point in decimal degrees.
        lat2: Latitude of the second point in decimal degrees.
        lon2: Longitude of the second point in decimal degrees.

    Returns:
        Distance between the two points in kilometers.

    Example:
        >>> haversine_distance(40.7128, -74.0060, 34.0522, -118.2437)
        3940.0  # Approximate distance NYC → LA
    """
    # Convert decimal degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    # Differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    # Haversine formula
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return EARTH_RADIUS_KM * c


def bounding_box(
    latitude: float, longitude: float, distance_km: float
) -> tuple[float, float, float, float]:
    """
    Calculate a latitude/longitude bounding box around a center point.

    This is used as a fast pre-filter in SQL before applying the more
    accurate (but slower) Haversine formula in Python. The bounding box
    is intentionally slightly larger than the true circle to avoid
    missing edge-case results.

    Args:
        latitude: Center latitude in decimal degrees.
        longitude: Center longitude in decimal degrees.
        distance_km: Radius of the search area in kilometers.

    Returns:
        A tuple of (min_lat, max_lat, min_lon, max_lon) in decimal degrees.
    """
    # Approximate degrees per km (varies by latitude, this is conservative)
    lat_delta = distance_km / 111.0  # 1 degree latitude ≈ 111 km
    lon_delta = distance_km / (111.0 * math.cos(math.radians(latitude)))

    min_lat = latitude - lat_delta
    max_lat = latitude + lat_delta
    min_lon = longitude - lon_delta
    max_lon = longitude + lon_delta

    return min_lat, max_lat, min_lon, max_lon
