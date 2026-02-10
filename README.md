# GNSim: Global Navigation Satellite System Simulator

![GNSim Banner](public/artifacts/skyplot.png)

## Overview

**GNSim** is a comprehensive GNSS simulation project developed as part of the coursework for **AH2923 Global Navigation Satellite Systems**. It provides a full-stack simulation environment for understanding satellite orbits, signal propagation, error sources, and position estimation algorithms.

This project implements a "maximal syllabus" coverage, including:
- **Satellite Orbits**: Keplerian propagation to ECEF coordinates.
- **Coordinate Systems**: WGS84 ECEF, Geodetic (Lat/Lon/Alt), and Local Tangent Plane (ENU).
- **Signal Simulation**: Pseudorange generation with realistic error models.
- **Atmospheric Effects**: Ionospheric (Klobuchar-like) and Tropospheric (Saastamoinen) delays.
- **Position Estimation**: Least Squares Solver with Dilution of Precision (DOP) calculation.
- **Visualization**: Interactive web dashboard and static analysis plots.

## Project Structure

The project is built as a modern web application:
- **Backend**: Python (FastAPI) for scientific computing and GNSS logic.
- **Frontend**: Next.js (React) for the interactive dashboard.
- **Testing**: Comprehensive Unit Tests (pytest) and End-to-End Tests (Playwright).

## Syllabus Mapping (AH2923)

| Syllabus Topic | Implementation in GNSim |
|----------------|-------------------------|
| **Estimation and representation of satellite orbits** | `api/gnss/orbit.py`: Keplerian to ECEF propagation. |
| **Geodetic reference systems** | `api/gnss/coordinates.py`: WGS84 transformations. |
| **GNSS satellite signals and error sources** | `api/gnss/simulation.py`: Clock bias, noise simulation. |
| **Modelling atmospheric effects** | `api/gnss/atmosphere.py`: Ionosphere & Troposphere models. |
| **Estimation of positions** | `api/gnss/solver.py`: Least Squares Estimation (SPP). |
| **Statistical methods** | `api/gnss/solver.py`: DOP (GDOP, PDOP, HDOP, VDOP) calculation. |

## Simulation Artifacts

The following plots were generated from a 24-hour simulation scenario in Stockholm (Lat: 59.3293°, Lon: 18.0686°).

### Satellite Visibility (Skyplot)
A polar plot showing the azimuth and elevation of visible satellites over 24 hours.
![Skyplot](public/artifacts/skyplot.png)

### Position Error Analysis
Scatter plot of Horizontal Position Error (East vs North) showing the accuracy of the Single Point Positioning (SPP) solution.
![Error Scatter](public/artifacts/error_scatter.png)

### Dilution of Precision (DOP)
Time series of Geometric (GDOP) and Position (PDOP) Dilution of Precision, indicating satellite geometry quality.
![DOP Plot](public/artifacts/dop_plot.png)

## Getting Started

### Prerequisites
- Python 3.8+
- Node.js 18+

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/gnsim.git
    cd gnsim
    ```

2.  **Install Python Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Install Node.js Dependencies:**
    ```bash
    npm install
    ```

### Running Locally

1.  **Start the Development Server:**
    ```bash
    npm run dev
    ```
    This will start the Next.js frontend on `http://localhost:3000` and proxy API requests to the Python backend (handled by Vercel dev or running `uvicorn` separately if configured).

    *Note: For a robust local setup outside Vercel, run backend and frontend separately:*

    *Terminal 1 (Backend):*
    ```bash
    uvicorn api.index:app --reload --port 8000
    ```

    *Terminal 2 (Frontend):*
    ```bash
    npm run dev -- --port 3000
    ```

2.  **Access the Dashboard:**
    Open [http://localhost:3000](http://localhost:3000) in your browser.

### Running Tests

1.  **Unit Tests (Python):**
    ```bash
    pytest tests/
    ```

2.  **End-to-End Tests (Playwright):**
    ```bash
    playwright install
    pytest e2e/
    ```

### Generating Artifacts
To regenerate the static plots for this README:
```bash
python3 scripts/generate_artifacts.py
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
