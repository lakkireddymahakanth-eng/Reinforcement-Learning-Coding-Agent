import pytest
from solution import solve

CASES = [([17], 4), ([558630], 747), ([116192], 340)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
