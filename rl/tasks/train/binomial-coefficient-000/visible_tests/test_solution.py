import pytest
from solution import solve

CASES = [([5, 2], 10)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
