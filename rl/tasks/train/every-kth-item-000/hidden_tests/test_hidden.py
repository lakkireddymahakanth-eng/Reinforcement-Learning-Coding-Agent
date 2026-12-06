import pytest
from solution import solve

CASES = [([[], 3], []), ([['a', 'd', 'a', 'f', 'e', 'f', 'a'], 3], ['a', 'f', 'a']), ([['b', 'e', 'd', 'e', 'b', 'e', 'd'], 4], ['b', 'b']), ([['b', 'c', 'c', 'd', 'd', 'e', 'c'], 3], ['b', 'd', 'c']), ([['c', 'a', 'e', 'a', 'a', 'b', 'a', 'f'], 2], ['c', 'e', 'a', 'a']), ([['a', 'e', 'e', 'd', 'e', 'c', 'a'], 4], ['a', 'e']), ([['f', 'd', 'a', 'e', 'b', 'a', 'e'], 4], ['f', 'b']), ([['b', 'd', 'f', 'd', 'e', 'e', 'd', 'c', 'f'], 4], ['b', 'e', 'f']), ([['b', 'b', 'b', 'f', 'e', 'e', 'd', 'd'], 2], ['b', 'b', 'e', 'd']), ([['a', 'e', 'd', 'b', 'd', 'b', 'f', 'c'], 2], ['a', 'd', 'd', 'f']), ([['e', 'e', 'a', 'a'], 4], ['e']), ([['a', 'a', 'c', 'b', 'e', 'b', 'e', 'f', 'd'], 2], ['a', 'c', 'e', 'e', 'd']), ([['f', 'a', 'd', 'a', 'd', 'a', 'a', 'd'], 3], ['f', 'a', 'a'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
