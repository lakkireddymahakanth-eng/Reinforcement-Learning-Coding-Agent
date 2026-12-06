import pytest
from solution import solve

CASES = [([[1, 2, 2, 3]], 6), ([[-3, -2, -1, -1, 5, 0, -3, 1, 3, 2]], 5), ([[-4, 4]], 0)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
