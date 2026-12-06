import pytest
from solution import solve

CASES = [(['  alpha \n beta\t gamma  '], 'alpha beta gamma')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
