import pytest
from solution import solve

CASES = [([[997, 1000, 1002, 1008], 1001], -1), ([[], 1000], -1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
