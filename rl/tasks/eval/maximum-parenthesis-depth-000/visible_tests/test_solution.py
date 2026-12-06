import pytest
from solution import solve

CASES = [(['(1+(2*3)+((8)/4))+1'], 3), (['(7+(4*((9+7)*((0+3)*(7*2)))))'], 5), (['3*(6+2*8+8)*2+5'], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
