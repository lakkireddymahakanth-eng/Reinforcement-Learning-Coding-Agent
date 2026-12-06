import pytest
from solution import solve

CASES = [([[9, 11, -13, 1, 17, 16, 10, 4, 15, 7, -2, 17]], 107), ([[15]], 15), ([[19, -10, -1, 12, 6, 20, -14]], 57)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
