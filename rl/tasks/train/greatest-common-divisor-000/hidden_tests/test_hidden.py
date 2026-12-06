import pytest
from solution import solve

CASES = [([0, 0], 0), ([56, 40], 8), ([-6, 60], 6), ([-10, 60], 10), ([-18, 27], 9), ([-22, 40], 2), ([-45, 25], 5), ([60, -33], 3), ([57, 19], 19), ([-52, -60], 4), ([-22, -55], 11), ([19, 59], 1), ([-32, -40], 8)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
