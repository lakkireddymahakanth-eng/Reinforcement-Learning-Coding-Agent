import pytest
from solution import solve

CASES = [([23], 4), ([1789], 9), ([1536], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
