
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import math
import numpy as np

# Import GNSS Logic
# Note: In Vercel, the root is likely the project root, so we import from api.gnss
try:
    from api.gnss.simulation import simulate_measurements
    from api.gnss.solver import least_squares_positioning
    from api.gnss.coordinates import ecef_to_geodetic
except ImportError:
    # For local development if running uvicorn from root
    from .gnss.simulation import simulate_measurements
    from .gnss.solver import least_squares_positioning
    from .gnss.coordinates import ecef_to_geodetic

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimulationRequest(BaseModel):
    lat: float
    lon: float
    h: float = 0.0
    time: float = 0.0

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/api/simulate")
def simulate(
    lat: float = Query(..., description="Receiver Latitude"),
    lon: float = Query(..., description="Receiver Longitude"),
    time: float = Query(0.0, description="Simulation time in seconds from epoch")
):
    """
    Simulate GNSS measurements and estimate position.
    """
    # 1. Simulate Measurements
    sim_result = simulate_measurements(lat, lon, 0.0, time)
    measurements = sim_result['measurements']
    true_pos_ecef = sim_result['receiver_pos']

    if len(measurements) < 4:
        return {
            "error": "Not enough satellites visible",
            "visible_count": len(measurements)
        }

    # Prepare data for solver
    pseudoranges = [m['pr'] for m in measurements]
    sat_positions = [[m['x'], m['y'], m['z']] for m in measurements]

    # 2. Solve Position
    # Initial guess: Center of Earth (0,0,0) or a rough estimate
    # For better convergence, let's start at (0,0,0) as in the solver default
    solution = least_squares_positioning(pseudoranges, sat_positions)

    if not solution:
        return {"error": "Position solution failed to converge"}

    est_pos_ecef = solution['position']
    est_lat, est_lon, est_h = ecef_to_geodetic(*est_pos_ecef)

    # Calculate Error
    pos_error = np.sqrt(
        (est_pos_ecef[0] - true_pos_ecef[0])**2 +
        (est_pos_ecef[1] - true_pos_ecef[1])**2 +
        (est_pos_ecef[2] - true_pos_ecef[2])**2
    )

    # Format Response
    response = {
        "simulation_time": time,
        "true_position": {
            "lat": lat,
            "lon": lon,
            "ecef": true_pos_ecef
        },
        "estimated_position": {
            "lat": est_lat,
            "lon": est_lon,
            "h": est_h,
            "ecef": est_pos_ecef
        },
        "error_meters": pos_error,
        "dop": solution['dop'],
        "satellites": [
            {
                "id": m['sat_id'],
                "az": m['az'],
                "el": m['el'],
                "pr": m['pr'],
                "residual": solution['residuals'][i],
                "errors": m['errors']
            }
            for i, m in enumerate(measurements)
        ]
    }

    return response
