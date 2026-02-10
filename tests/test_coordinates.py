
import pytest
import math
import numpy as np
from api.gnss.coordinates import ecef_to_geodetic, geodetic_to_ecef, ecef_to_enu

def test_coordinate_roundtrip():
    # Stockholm roughly
    lat, lon, h = 59.3293, 18.0686, 50.0

    x, y, z = geodetic_to_ecef(lat, lon, h)

    lat_out, lon_out, h_out = ecef_to_geodetic(x, y, z)

    assert lat == pytest.approx(lat_out, abs=1e-8)
    assert lon == pytest.approx(lon_out, abs=1e-8)
    assert h == pytest.approx(h_out, abs=1e-3)

def test_enu_origin():
    # Origin should be 0,0,0
    lat, lon, h = 0.0, 0.0, 0.0
    x, y, z = geodetic_to_ecef(lat, lon, h)

    e, n, u = ecef_to_enu(x, y, z, lat, lon, h)

    assert e == pytest.approx(0.0)
    assert n == pytest.approx(0.0)
    assert u == pytest.approx(0.0)

def test_enu_direction():
    # Move East from 0,0
    lat, lon, h = 0.0, 0.0, 0.0
    x0, y0, z0 = geodetic_to_ecef(lat, lon, h)

    # Move 1 deg longitude east approx 111km
    lat1, lon1 = 0.0, 1.0
    x1, y1, z1 = geodetic_to_ecef(lat1, lon1, h)

    e, n, u = ecef_to_enu(x1, y1, z1, lat, lon, h)

    assert e > 0
    assert abs(n) < 1000 # Should be small due to curvature
    assert abs(u) < 1000 # Should be small (curvature drops)
