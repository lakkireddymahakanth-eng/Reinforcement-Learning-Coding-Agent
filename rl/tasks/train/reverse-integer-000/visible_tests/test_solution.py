import pytest
from solution import solve

CASES = [([-120], -21)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
