import pytest
from solution import solve

CASES = [(['abc'], 0), (['aBD'], 2), (['!!cBDaB1c'], 3), (['DBD!!aaBc'], 4), (['B1DaBBB11'], 5), (['aaa!c!'], 0), (['c1!1B1'], 1), (['DB!!'], 2), (['aBBD'], 3), (['BccDB11B'], 4), (['DDBaBBaa!'], 5), ([''], 0), (['Dc1c'], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
