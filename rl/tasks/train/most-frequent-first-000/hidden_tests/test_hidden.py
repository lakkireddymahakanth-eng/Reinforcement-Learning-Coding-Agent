import pytest
from solution import solve

CASES = [([[]], None), ([['b', 'd', 'd', 'a', 'a', 'b', 'b']], 'b'), ([['d']], 'd'), ([['b', 'a', 'c', 'c', 'c', 'a', 'c', 'b']], 'c'), ([['a', 'a', 'b', 'a', 'a', 'b', 'd', 'd']], 'a'), ([['b', 'b']], 'b'), ([['d', 'b', 'c', 'a', 'd', 'b']], 'd'), ([['c', 'a', 'b', 'b', 'a', 'c', 'b', 'c']], 'c'), ([['a', 'c', 'd']], 'a'), ([['a', 'b', 'c', 'd', 'a', 'b', 'b']], 'b'), ([['c', 'd', 'b', 'd']], 'd'), ([['d', 'c', 'c']], 'c'), ([['a']], 'a')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
