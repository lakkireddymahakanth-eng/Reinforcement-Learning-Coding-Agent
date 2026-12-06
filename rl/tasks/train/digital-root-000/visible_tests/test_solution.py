import pytest
from solution import solve

CASES = [([9875], 2), ([99918], 9), ([75662], 8)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
