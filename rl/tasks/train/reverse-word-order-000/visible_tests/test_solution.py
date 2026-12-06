import pytest
from solution import solve

CASES = [(['  red   blue green '], 'green blue red')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
