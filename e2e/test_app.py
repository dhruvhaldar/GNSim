
import pytest
import subprocess
import time
import requests
from playwright.sync_api import Page, expect

# Fixture to start backend and frontend
@pytest.fixture(scope="module")
def app_server():
    # Start Backend
    print("Starting Backend...")
    backend = subprocess.Popen(
        ["uvicorn", "api.index:app", "--host", "127.0.0.1", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Wait for backend to be ready
    backend_ready = False
    for _ in range(30):
        try:
            resp = requests.get("http://127.0.0.1:8000/api/health")
            if resp.status_code == 200:
                backend_ready = True
                break
        except requests.ConnectionError:
            time.sleep(1)

    if not backend_ready:
        backend.terminate()
        raise RuntimeError("Backend failed to start")

    print("Backend started.")

    # Start Frontend
    # Note: 'npm run dev' runs next dev.
    # We need to make sure NEXT_PUBLIC_API_URL or rewrites are working.
    # next.config.js handles rewrites to http://127.0.0.1:8000/api/:path* in dev mode.

    print("Starting Frontend...")
    frontend = subprocess.Popen(
        ["npm", "run", "dev", "--", "--port", "3000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Wait for frontend to be ready
    frontend_ready = False
    for _ in range(120): # Increase to 120s
        try:
            # We just check if port is open, but nextjs builds on first request usually.
            # Use timeout to prevent hanging
            resp = requests.get("http://127.0.0.1:3000", timeout=2)
            if resp.status_code == 200:
                frontend_ready = True
                break
        except (requests.ConnectionError, requests.Timeout):
            time.sleep(1)

    if not frontend_ready:
        backend.terminate()
        frontend.terminate()
        # Print logs
        print("Frontend STDOUT:", frontend.stdout.read())
        print("Frontend STDERR:", frontend.stderr.read())
        raise RuntimeError("Frontend failed to start")

    print("Frontend started.")

    yield "http://127.0.0.1:3000"

    print("Stopping servers...")
    backend.terminate()
    frontend.terminate()

def test_gnss_simulation_flow(page: Page, app_server):
    page.on("console", lambda msg: print(f"CONSOLE: {msg.text}"))

    # Navigate to app
    page.goto(app_server)

    # Check title
    expect(page).to_have_title("GNSim - Global Navigation Satellite System Simulator")

    # Check if inputs exist
    lat_input = page.locator('input[type="number"]').first
    expect(lat_input).to_be_visible()

    # Wait for initial load to complete.
    # It should either show results (Results header) or an error.
    # Or at least the button should be "Run Simulation" and enabled.

    # Wait for "Simulating..." to NOT be present (in case we caught it early)
    expect(page.get_by_text("Simulating...")).to_be_hidden(timeout=30000)

    simulate_btn = page.get_by_role("button", name="Run Simulation")
    expect(simulate_btn).to_be_visible(timeout=30000)
    expect(simulate_btn).to_be_enabled()

    # Click Simulate button
    simulate_btn.click()

    # Wait for results
    # We look for "Results" text or specific output
    results_header = page.get_by_role("heading", name="Results")
    expect(results_header).to_be_visible(timeout=10000)

    # Check if error meters is displayed and valid (number)
    # The text is "Position Error: X.XX m"
    # We can check for "Position Error:" text
    expect(page.get_by_text("Position Error:")).to_be_visible()

    # Check if Skyplot exists
    expect(page.get_by_text("Satellite Skyplot")).to_be_visible()

    # Take a screenshot
    page.screenshot(path="public/artifacts/e2e_screenshot.png")
