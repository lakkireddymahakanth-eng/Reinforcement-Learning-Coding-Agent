import pytest
from solution import solve

CASES = [(['  red   blue green '], 'green blue red'), (['green\tlove  '], 'love green'), (['tree\ttea\teat\tred tea\tred  '], 'red tea red eat tea tree')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
