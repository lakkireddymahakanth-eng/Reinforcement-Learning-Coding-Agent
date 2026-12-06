import pytest
from solution import solve

CASES = [([[0, 0, 2], [-2, 0, 1]], [-2, 0, 0, 0, 1, 2]), ([[-10, -10, -5, -4, -3, -2, 0, 2, 5], [0, 6, 7, 9]], [-10, -10, -5, -4, -3, -2, 0, 0, 2, 5, 6, 7, 9]), ([[-7, -4, 8, 10], [-7, -5, -4, 0, 9]], [-7, -7, -5, -4, -4, 0, 8, 9, 10])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
