import pytest
from solution import solve

CASES = [([['a', 'b', 'a', 'b']], 'a'), ([['c', 'a', 'd', 'c']], 'c'), ([['a', 'b', 'd', 'c', 'c', 'b', 'a']], 'a')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
