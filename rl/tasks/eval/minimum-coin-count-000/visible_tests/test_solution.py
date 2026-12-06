import pytest
from solution import solve

CASES = [([[1, 2, 5], 11], 3), ([[1], 3], 3), ([[7, 8, 11], 18], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
