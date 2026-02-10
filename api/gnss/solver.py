
import numpy as np
from .coordinates import ecef_to_geodetic, geodetic_to_ecef, ecef_to_enu
from .constants import C

def least_squares_positioning(pseudoranges, sat_positions, initial_guess=(0,0,0)):
    """
    Estimate receiver position using Least Squares.

    Args:
        pseudoranges (list): Measured pseudoranges [m].
        sat_positions (list): List of (x, y, z) satellite coordinates [m].
        initial_guess (tuple): (x, y, z) initial guess for receiver position.

    Returns:
        dict: {
            'position': (x, y, z),
            'clock_bias': bias [m],
            'dop': { 'GDOP', 'PDOP', 'HDOP', 'VDOP' },
            'residuals': [m]
        }
    """
    x, y, z = initial_guess
    b = 0.0 # Clock bias in meters

    n_sats = len(pseudoranges)
    if n_sats < 4:
        raise ValueError("Need at least 4 satellites for positioning")

    # Iterate
    for i in range(10):
        G = [] # Geometry matrix
        dp = [] # Delta pseudorange vector

        for j in range(n_sats):
            xs, ys, zs = sat_positions[j]
            pr_measured = pseudoranges[j]

            # Geometric distance
            dist = np.sqrt((xs - x)**2 + (ys - y)**2 + (zs - z)**2)

            # Predicted pseudorange
            pr_predicted = dist + b

            # Line of sight vector
            lx = (xs - x) / dist
            ly = (ys - y) / dist
            lz = (zs - z) / dist

            G.append([-lx, -ly, -lz, 1.0])
            dp.append(pr_measured - pr_predicted)

        G = np.array(G)
        dp = np.array(dp)

        # Weighted Least Squares (here Identity weight)
        # dx = (G^T G)^-1 G^T dp

        try:
            # Normal equations
            GTG = G.T @ G
            GTG_inv = np.linalg.inv(GTG)
            dx = GTG_inv @ G.T @ dp

            x += dx[0]
            y += dx[1]
            z += dx[2]
            b += dx[3]

            if np.linalg.norm(dx[0:3]) < 1e-4:
                break
        except np.linalg.LinAlgError:
            return None # Matrix singular

    # Calculate DOP
    # Q = (G^T G)^-1 in local frame... first we have it in ECEF
    # Transform Q to ENU to get HDOP/VDOP

    lat, lon, h = ecef_to_geodetic(x, y, z)

    # Rotation matrix from ECEF to ENU
    phi = np.radians(lat)
    lam = np.radians(lon)

    sin_p = np.sin(phi); cos_p = np.cos(phi)
    sin_l = np.sin(lam); cos_l = np.cos(lam)

    R = np.array([
        [-sin_l,           cos_l,          0],
        [-sin_p * cos_l, -sin_p * sin_l, cos_p],
        [cos_p * cos_l,   cos_p * sin_l, sin_p]
    ])

    # Covariance in ECEF (assuming UERE = 1)
    # The last row/col of GTG_inv corresponds to time, we need top-left 3x3 for position
    Q_ecef = GTG_inv[:3, :3]

    # Covariance in ENU: Q_enu = R * Q_ecef * R^T
    Q_enu = R @ Q_ecef @ R.T

    # DOPs
    # GDOP: sqrt(trace(GTG_inv))
    # PDOP: sqrt(Q_ecef[0,0] + Q_ecef[1,1] + Q_ecef[2,2]) = sqrt(trace(Q_enu))
    # HDOP: sqrt(Q_enu[0,0] + Q_enu[1,1]) (East + North)
    # VDOP: sqrt(Q_enu[2,2]) (Up)
    # TDOP: sqrt(GTG_inv[3,3])

    gdop = np.sqrt(np.trace(GTG_inv))
    pdop = np.sqrt(np.trace(Q_enu))
    hdop = np.sqrt(Q_enu[0,0] + Q_enu[1,1])
    vdop = np.sqrt(Q_enu[2,2])

    residuals = dp # Final residuals approx

    return {
        'position': (x, y, z),
        'clock_bias': b,
        'dop': {
            'gdop': float(gdop),
            'pdop': float(pdop),
            'hdop': float(hdop),
            'vdop': float(vdop)
        },
        'residuals': residuals.tolist()
    }
