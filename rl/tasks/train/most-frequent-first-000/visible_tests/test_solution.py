import pytest
from solution import solve

CASES = [([['a', 'b', 'a', 'b']], 'a')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
