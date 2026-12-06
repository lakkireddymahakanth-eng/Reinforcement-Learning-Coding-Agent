import pytest
from solution import solve

CASES = [([[1, 2, 2, 4], 2], 1), ([[-8, -6, -4, -1, 0, 2, 2], 10], 7), ([[-9, -5, -4, -2, -1, 6, 8, 9, 10], 7], 6)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
