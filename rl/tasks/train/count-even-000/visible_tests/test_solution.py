import pytest
from solution import solve

CASES = [([[1, 2, 4, 5]], 2), ([[-8, -7, 6, 6, -4, -5, -8, -6, 3]], 6), ([[-6, -4]], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
