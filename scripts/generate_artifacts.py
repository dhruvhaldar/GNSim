
import sys
import os
import matplotlib.pyplot as plt
import numpy as np

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.gnss.simulation import simulate_measurements
from api.gnss.solver import least_squares_positioning
from api.gnss.coordinates import ecef_to_geodetic, ecef_to_enu

def generate_artifacts():
    print("Generating artifacts...")
    os.makedirs('public/artifacts', exist_ok=True)

    # Simulation Parameters
    lat0, lon0, h0 = 59.3293, 18.0686, 50.0 # Stockholm
    start_time = 0.0
    duration = 24 * 3600
    interval = 300 # Every 5 minutes

    times = np.arange(start_time, duration, interval)

    errors_e = []
    errors_n = []
    errors_u = []
    gdops = []
    pdops = []
    visible_sats_az = []
    visible_sats_el = []

    print(f"Simulating {len(times)} epochs...")

    for t in times:
        sim = simulate_measurements(lat0, lon0, h0, t)
        measurements = sim['measurements']
        true_pos = sim['receiver_pos']

        # Collect skyplot data
        for m in measurements:
            visible_sats_az.append(m['az'])
            visible_sats_el.append(m['el'])

        # Solve
        if len(measurements) >= 4:
            pseudoranges = [m['pr'] for m in measurements]
            sat_positions = [[m['x'], m['y'], m['z']] for m in measurements]

            sol = least_squares_positioning(pseudoranges, sat_positions)

            if sol:
                est_pos = sol['position']
                gdops.append(sol['dop']['gdop'])
                pdops.append(sol['dop']['pdop'])

                # Calculate ENU error
                e, n, u = ecef_to_enu(est_pos[0], est_pos[1], est_pos[2], lat0, lon0, h0)
                errors_e.append(e)
                errors_n.append(n)
                errors_u.append(u)
            else:
                gdops.append(np.nan)
                pdops.append(np.nan)
                errors_e.append(np.nan)
                errors_n.append(np.nan)
                errors_u.append(np.nan)
        else:
            gdops.append(np.nan)
            pdops.append(np.nan)
            errors_e.append(np.nan)
            errors_n.append(np.nan)
            errors_u.append(np.nan)

    # 1. Skyplot
    print("Plotting Skyplot...")
    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_subplot(111, projection='polar')

    # Convert Azimuth to radians (and swap to be clockwise from North if needed, but standard polar is CCW from East)
    # GNSS Azimuth: 0 is North, 90 is East.
    # Polar plot: 0 is East, 90 is North.
    # So Theta = 90 - Az
    az_rad = np.radians(visible_sats_az)
    theta = np.pi/2 - az_rad

    # Elevation: 90 at center, 0 at edge.
    # Radius r = 90 - El
    r = 90.0 - np.array(visible_sats_el)

    ax.scatter(theta, r, s=1, alpha=0.5, c='blue')
    ax.set_rmax(90)
    ax.set_rticks([0, 30, 60, 90])  # Less radial ticks
    ax.set_yticklabels(['90', '60', '30', '0'])  # 0 at edge
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1) # Clockwise
    ax.set_title("24h Satellite Visibility (Stockholm)", va='bottom')
    plt.savefig('public/artifacts/skyplot.png', dpi=100)
    plt.close()

    # 2. Position Error Scatter
    print("Plotting Error Scatter...")
    plt.figure(figsize=(8, 8))
    plt.scatter(errors_e, errors_n, s=5, alpha=0.5)
    plt.grid(True)
    plt.axis('equal')
    plt.xlabel('East Error (m)')
    plt.ylabel('North Error (m)')
    plt.title('Horizontal Position Error Scatter')
    # Draw circle of 95%
    # rad = np.percentile(np.sqrt(np.array(errors_e)**2 + np.array(errors_n)**2), 95)
    # circle = plt.Circle((0, 0), rad, color='r', fill=False, label='95%')
    # plt.gca().add_patch(circle)
    # plt.legend()
    plt.savefig('public/artifacts/error_scatter.png', dpi=100)
    plt.close()

    # 3. DOP Plot
    print("Plotting DOP...")
    plt.figure(figsize=(10, 5))
    hours = times / 3600.0
    plt.plot(hours, gdops, label='GDOP')
    plt.plot(hours, pdops, label='PDOP')
    plt.grid(True)
    plt.xlabel('Time (hours)')
    plt.ylabel('DOP Value')
    plt.title('Dilution of Precision over 24h')
    plt.legend()
    plt.savefig('public/artifacts/dop_plot.png', dpi=100)
    plt.close()

    print("Artifacts generated successfully.")

if __name__ == '__main__':
    generate_artifacts()
