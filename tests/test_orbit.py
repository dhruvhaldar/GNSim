
import pytest
import math
from api.gnss.orbit import kepler_to_ecef
from api.gnss.constants import DEG2RAD

def test_kepler_circular_equatorial():
    # Circular orbit in equatorial plane
    a = 26560000.0
    e = 0.0
    i = 0.0
    Omega = 0.0
    w = 0.0
    M0 = 0.0
    t0 = 0.0

    # At t=0, should be at (a, 0, 0) in inertial frame
    # But ECEF rotates with Earth.
    # At t=0, Earth rotation angle is 0 (if we assume t=0 aligns with Greenwich siderial time 0)
    # Our simplified model assumes Omega_k = Omega - OMEGA_E * tk

    x, y, z = kepler_to_ecef(a, e, i, Omega, w, M0, 0.0, t0)

    assert x == pytest.approx(a, rel=1e-5)
    assert y == pytest.approx(0.0, abs=1.0)
    assert z == pytest.approx(0.0, abs=1.0)

def test_kepler_inclined():
    # 90 deg inclination (polar), circular
    a = 10000000.0
    e = 0.0
    i = 90.0 * DEG2RAD
    Omega = 0.0
    w = 0.0
    M0 = 0.0 # At ascending node (equator)
    t0 = 0.0

    # At t=0
    x, y, z = kepler_to_ecef(a, e, i, Omega, w, M0, 0.0, t0)
    # Should be at (a, 0, 0) because argument of latitude u = w + nu = 0
    # In orbital plane: x'=a, y'=0.
    # Rotation by Omega=0, i=90:
    # x = x' = a
    # y = y' * cos(i) = 0
    # z = y' * sin(i) = 0
    assert x == pytest.approx(a, rel=1e-5)
    assert y == pytest.approx(0.0, abs=1.0)
    assert z == pytest.approx(0.0, abs=1.0)

    # Advance 90 degrees in anomaly (quarter period)
    # Period T = 2*pi * sqrt(a^3/GM). But let's just force Mean Anomaly M = pi/2
    # We can pass t such that M becomes pi/2? No, M is calculated inside based on t.
    # Or we can just set M0 = pi/2 and t=0.

    M0 = 90.0 * DEG2RAD
    x, y, z = kepler_to_ecef(a, e, i, Omega, w, M0, 0.0, t0)

    # u = 90 deg.
    # x' = 0, y' = a
    # x = 0
    # y = a * cos(90) = 0
    # z = a * sin(90) = a
    assert x == pytest.approx(0.0, abs=1.0)
    assert y == pytest.approx(0.0, abs=1.0)
    assert z == pytest.approx(a, rel=1e-5)
