import pytest
from solution import solve

CASES = [([-120], -21), ([-6409], -9046), ([7670], 767)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
