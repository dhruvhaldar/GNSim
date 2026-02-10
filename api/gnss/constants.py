
# WGS84 Constants
WGS84_A = 6378137.0          # Semi-major axis [m]
WGS84_F = 1.0 / 298.257223563 # Flattening
WGS84_B = WGS84_A * (1.0 - WGS84_F) # Semi-minor axis [m]
WGS84_E2 = WGS84_F * (2.0 - WGS84_F) # Eccentricity squared

# GPS Constants
GM = 3.986005e14             # Earth's gravitational constant [m^3/s^2]
OMEGA_E = 7.2921151467e-5    # Earth's rotation rate [rad/s]
C = 299792458.0              # Speed of light [m/s]

# Mathematical Constants
import math
PI = math.pi
DEG2RAD = PI / 180.0
RAD2DEG = 180.0 / PI
