import pytest
from solution import solve

CASES = [(['Listen', 'silent'], True), (['eAAdeAe', 'AAedAeey'], False), (['Acd', 'cAd'], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
