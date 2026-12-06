import pytest
from solution import solve

CASES = [(['red blue'], 'der eulb'), ([' red tan \n '], 'der nat'), ([' SKY\tdata\tcode green \n tan \n '], 'YKS atad edoc neerg nat')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
