
import math
import numpy as np
from .constants import GM, OMEGA_E

def kepler_to_ecef(a, e, i, Omega, w, M0, t, t0):
    """
    Convert Keplerian orbital elements to ECEF coordinates.

    Args:
        a (float): Semi-major axis [m]
        e (float): Eccentricity
        i (float): Inclination [rad]
        Omega (float): Longitude of ascending node [rad]
        w (float): Argument of perigee [rad]
        M0 (float): Mean anomaly at reference time [rad]
        t (float): Current time [s]
        t0 (float): Reference time [s]

    Returns:
        tuple: (x, y, z) ECEF coordinates [m]
    """
    # Mean motion
    n = math.sqrt(GM / a**3)

    # Time since reference epoch
    tk = t - t0

    # Mean anomaly
    Mk = M0 + n * tk

    # Solve Kepler's equation for Eccentric Anomaly (E) iteratively
    E = Mk
    for _ in range(10):
        E_new = Mk + e * math.sin(E)
        if abs(E_new - E) < 1e-12:
            break
        E = E_new

    # True Anomaly (nu)
    sin_nu = (math.sqrt(1 - e**2) * math.sin(E)) / (1 - e * math.cos(E))
    cos_nu = (math.cos(E) - e) / (1 - e * math.cos(E))
    nu = math.atan2(sin_nu, cos_nu)

    # Argument of Latitude (u)
    u = w + nu

    # Radial Distance (r)
    r = a * (1 - e * math.cos(E))

    # Position in orbital plane
    x_prime = r * math.cos(u)
    y_prime = r * math.sin(u)

    # Corrected Longitude of Ascending Node (Omega_k)
    # Accounting for Earth's rotation during signal propagation (simplified)
    # Here we just account for Earth rotation since t0
    Omega_k = Omega - OMEGA_E * tk

    # ECEF Coordinates
    x = x_prime * math.cos(Omega_k) - y_prime * math.cos(i) * math.sin(Omega_k)
    y = x_prime * math.sin(Omega_k) + y_prime * math.cos(i) * math.cos(Omega_k)
    z = y_prime * math.sin(i)

    return x, y, z
