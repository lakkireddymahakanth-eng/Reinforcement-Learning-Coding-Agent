import pytest
from solution import solve

CASES = [([[997, 1000, 1002, 1008], 1000], 1), ([[-7, -3, 3, 8, 10], 3], 2), ([[-1, 1, 2, 5, 10], 4], -1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
