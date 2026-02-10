
import math

def tropospheric_delay(elevation_deg, h=0):
    """
    Simple Tropospheric Model (e.g., simplified Saastamoinen).

    Args:
        elevation_deg (float): Elevation angle in degrees.
        h (float): Height of receiver in meters (default 0).

    Returns:
        float: Delay in meters.
    """
    if elevation_deg < 0:
        return 0.0 # Below horizon

    # Avoid division by zero at zenith or very low angles (clamp to 5 deg)
    el_rad = math.radians(max(elevation_deg, 5.0))

    # Zenith hydrostatic delay (approx 2.3m) + wet delay (approx 0.2m)
    # Mapping function 1/sin(el)

    zhd = 2.3 * math.exp(-h/7000.0) # Scale height approx 7km
    zwd = 0.2 * math.exp(-h/2000.0) # Scale height approx 2km

    delay = (zhd + zwd) / math.sin(el_rad)
    return delay

def ionospheric_delay(elevation_deg, lat, local_time):
    """
    Very simplified Ionospheric Model (Klobuchar-like conceptually).
    Real Klobuchar requires 8 coefficients and complicated geometry.
    This is a simulation placeholder that varies with day/night and elevation.

    Args:
        elevation_deg (float): Elevation angle in degrees.
        lat (float): Latitude of receiver (proxy for geomagnetic lat).
        local_time (float): Local time in hours (0-24).

    Returns:
        float: Delay in meters.
    """
    if elevation_deg < 0:
        return 0.0

    # Vertical TEC varies with local time (peak at 14:00)
    # Cosine function for day/night variation
    # Amp = 5m + 15m * cos(...)

    phase = (local_time - 14.0) / 24.0 * 2.0 * math.pi

    # Nighttime minimum (approx 5m), Daytime max (approx 20m)
    v_delay = 5.0 + 15.0 * max(0.0, math.cos(phase))

    # Mapping function (simplified)
    # M = 1 / sqrt(1 - (Re/(Re+h_ion) * cos(el))^2)
    # Simplified: 1 + 2 * ((90 - el)/90)^2
    mf = 1.0 + 2.0 * ((90.0 - elevation_deg) / 90.0)**2

    return v_delay * mf
