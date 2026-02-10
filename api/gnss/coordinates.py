
import math
import numpy as np
from .constants import WGS84_A, WGS84_E2, RAD2DEG, DEG2RAD

def ecef_to_geodetic(x, y, z):
    """
    Convert ECEF coordinates to Geodetic (Lat, Lon, Alt).
    Using iterative method or closed form. Here using a standard iterative approach.

    Args:
        x, y, z (float): ECEF coordinates [m]

    Returns:
        tuple: (lat [deg], lon [deg], h [m])
    """
    p = math.sqrt(x**2 + y**2)
    lon = math.atan2(y, x)

    # Initial guess for latitude
    lat = math.atan2(z, p * (1 - WGS84_E2))
    h = 0.0

    # Iterate
    for _ in range(5):
        sin_lat = math.sin(lat)
        N = WGS84_A / math.sqrt(1 - WGS84_E2 * sin_lat**2)
        h = p / math.cos(lat) - N
        lat = math.atan2(z, p * (1 - WGS84_E2 * (N / (N + h))))

    return math.degrees(lat), math.degrees(lon), h

def geodetic_to_ecef(lat, lon, h):
    """
    Convert Geodetic coordinates to ECEF.

    Args:
        lat (float): Latitude [deg]
        lon (float): Longitude [deg]
        h (float): Height [m]

    Returns:
        tuple: (x, y, z) ECEF coordinates [m]
    """
    lat_rad = math.radians(lat)
    lon_rad = math.radians(lon)

    sin_lat = math.sin(lat_rad)
    cos_lat = math.cos(lat_rad)
    sin_lon = math.sin(lon_rad)
    cos_lon = math.cos(lon_rad)

    N = WGS84_A / math.sqrt(1 - WGS84_E2 * sin_lat**2)

    x = (N + h) * cos_lat * cos_lon
    y = (N + h) * cos_lat * sin_lon
    z = (N * (1 - WGS84_E2) + h) * sin_lat

    return x, y, z

def ecef_to_enu(x, y, z, ref_lat, ref_lon, ref_h):
    """
    Convert ECEF to Local Tangent Plane (ENU).

    Args:
        x, y, z (float): Target ECEF coordinates
        ref_lat, ref_lon, ref_h (float): Reference point Geodetic coordinates

    Returns:
        tuple: (e, n, u) ENU coordinates [m]
    """
    ref_x, ref_y, ref_z = geodetic_to_ecef(ref_lat, ref_lon, ref_h)

    dx = x - ref_x
    dy = y - ref_y
    dz = z - ref_z

    lat_rad = math.radians(ref_lat)
    lon_rad = math.radians(ref_lon)

    sin_lat = math.sin(lat_rad)
    cos_lat = math.cos(lat_rad)
    sin_lon = math.sin(lon_rad)
    cos_lon = math.cos(lon_rad)

    e = -sin_lon * dx + cos_lon * dy
    n = -sin_lat * cos_lon * dx - sin_lat * sin_lon * dy + cos_lat * dz
    u = cos_lat * cos_lon * dx + cos_lat * sin_lon * dy + sin_lat * dz

    return e, n, u

def calculate_azimuth_elevation(sat_x, sat_y, sat_z, rec_lat, rec_lon, rec_h):
    """
    Calculate Azimuth and Elevation of a satellite relative to a receiver.

    Args:
        sat_x, sat_y, sat_z (float): Satellite ECEF coordinates
        rec_lat, rec_lon, rec_h (float): Receiver Geodetic coordinates

    Returns:
        tuple: (azimuth [deg], elevation [deg])
    """
    e, n, u = ecef_to_enu(sat_x, sat_y, sat_z, rec_lat, rec_lon, rec_h)

    az = math.atan2(e, n)
    el = math.atan2(u, math.sqrt(e**2 + n**2))

    az_deg = math.degrees(az)
    if az_deg < 0:
        az_deg += 360.0

    el_deg = math.degrees(el)

    return az_deg, el_deg
