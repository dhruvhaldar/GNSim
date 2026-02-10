
import math
import random
import numpy as np
from .constants import WGS84_A, GM, OMEGA_E, PI, DEG2RAD, RAD2DEG
from .orbit import kepler_to_ecef
from .coordinates import geodetic_to_ecef, calculate_azimuth_elevation
from .atmosphere import tropospheric_delay, ionospheric_delay

def generate_gps_constellation():
    """
    Generate a simplified GPS constellation (Walkers 24/6/1).
    24 satellites, 6 planes, 55 deg inclination.
    """
    sats = []

    # GPS Nominal Parameters
    a = 26560000.0 # Semi-major axis [m] (~20200 km altitude)
    e = 0.001      # Low eccentricity
    i = 55.0 * DEG2RAD

    # 6 Planes, 4 satellites per plane
    for plane in range(6):
        Omega = plane * (360.0 / 6.0) * DEG2RAD
        for sat_in_plane in range(4):
            # Staggered anomaly
            M0 = (sat_in_plane * (360.0 / 4.0) + plane * 15.0) * DEG2RAD

            sats.append({
                'id': f'G{plane*4 + sat_in_plane + 1:02d}',
                'a': a,
                'e': e,
                'i': i,
                'Omega': Omega,
                'w': 0.0,
                'M0': M0,
                't0': 0.0
            })
    return sats

def simulate_measurements(lat, lon, h, t, noise_std=2.0):
    """
    Simulate GNSS measurements for a receiver at a given location and time.

    Args:
        lat, lon (float): Receiver position [deg].
        h (float): Receiver height [m].
        t (float): Simulation time [s].
        noise_std (float): Standard deviation of measurement noise [m].

    Returns:
        dict: {
            'measurements': list of dicts (pr, sat_pos, sat_id, el, az, errors),
            'receiver_pos': (x, y, z) true ECEF,
            'visible_sats': count
        }
    """
    constellation = generate_gps_constellation()
    rec_x, rec_y, rec_z = geodetic_to_ecef(lat, lon, h)

    measurements = []

    # Receiver clock bias (simulated as a simple drift)
    # bias = 1e-5 * t_seconds * c ... let's just make it a constant large offset for realism
    # say 10 microseconds = 3000m
    rec_clk_bias_m = 3000.0 + 0.1 * t

    for sat in constellation:
        # Propagate satellite
        sx, sy, sz = kepler_to_ecef(
            sat['a'], sat['e'], sat['i'], sat['Omega'], sat['w'], sat['M0'], t, sat['t0']
        )

        # Calculate Az/El
        az, el = calculate_azimuth_elevation(sx, sy, sz, lat, lon, h)

        # Visibility mask (e.g. 10 degrees elevation)
        if el > 10.0:
            # True geometric range
            r = math.sqrt((sx - rec_x)**2 + (sy - rec_y)**2 + (sz - rec_z)**2)

            # Atmospheric delays
            tropo = tropospheric_delay(el, h)
            # Local time approximation from longitude and UTC t (assuming t is seconds from midnight UTC)
            # Local hour = (t/3600 + lon/15) % 24
            local_time = (t / 3600.0 + lon / 15.0) % 24.0
            iono = ionospheric_delay(el, lat, local_time)

            # Noise
            noise = random.gauss(0, noise_std)

            # Pseudorange = rho + c*dt + tropo + iono + noise
            # (Satellite clock error assumed corrected or 0 for this sim)
            pr = r + rec_clk_bias_m + tropo + iono + noise

            measurements.append({
                'sat_id': sat['id'],
                'x': sx,
                'y': sy,
                'z': sz,
                'pr': pr,
                'az': az,
                'el': el,
                'errors': {
                    'tropo': tropo,
                    'iono': iono,
                    'noise': noise,
                    'clock': rec_clk_bias_m
                }
            })

    return {
        'measurements': measurements,
        'receiver_pos': (rec_x, rec_y, rec_z),
        'visible_count': len(measurements)
    }
