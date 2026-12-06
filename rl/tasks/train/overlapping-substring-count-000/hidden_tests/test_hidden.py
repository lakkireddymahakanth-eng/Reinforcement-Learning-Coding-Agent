import pytest
from solution import solve

CASES = [(['abc', 'x'], 0)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
