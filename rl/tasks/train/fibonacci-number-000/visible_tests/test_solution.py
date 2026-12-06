import pytest
from solution import solve

CASES = [([7], 13), ([17], 1597), ([25], 75025)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
