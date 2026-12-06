import pytest
from solution import solve

CASES = [([[-2, 1, -3, 4, -1, 2, 1, -5]], 6)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
