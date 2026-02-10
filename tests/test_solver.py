
import pytest
import numpy as np
from api.gnss.solver import least_squares_positioning

def test_solver_perfect_conditions():
    # simulate perfect geometry
    # 4 satellites on axes
    R = 26000000.0
    sats = [
        [R, 0, 0],
        [-R, 0, 0],
        [0, R, 0],
        [0, 0, R]
    ]

    true_pos = (0, 0, 0) # Center of Earth
    bias = 0.0

    pseudoranges = []
    for s in sats:
        dist = np.sqrt(s[0]**2 + s[1]**2 + s[2]**2)
        pseudoranges.append(dist + bias)

    result = least_squares_positioning(pseudoranges, sats, initial_guess=(100, 100, 100))

    est_pos = result['position']
    assert est_pos[0] == pytest.approx(0.0, abs=0.1)
    assert est_pos[1] == pytest.approx(0.0, abs=0.1)
    assert est_pos[2] == pytest.approx(0.0, abs=0.1)
    assert result['clock_bias'] == pytest.approx(0.0, abs=0.1)

def test_solver_with_bias():
    # Same geometry, but add bias
    R = 26000000.0
    sats = [
        [R, 0, 0],
        [-R, 0, 0],
        [0, R, 0],
        [0, 0, R]
    ]

    bias = 1000.0
    pseudoranges = []
    for s in sats:
        dist = np.sqrt(s[0]**2 + s[1]**2 + s[2]**2)
        pseudoranges.append(dist + bias)

    result = least_squares_positioning(pseudoranges, sats, initial_guess=(100, 100, 100))

    est_pos = result['position']
    assert est_pos[0] == pytest.approx(0.0, abs=0.1)
    assert result['clock_bias'] == pytest.approx(bias, abs=0.1)
