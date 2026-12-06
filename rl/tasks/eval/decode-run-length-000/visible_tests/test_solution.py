import pytest
from solution import solve

CASES = [([[['a', 3], ['b', 1]]], 'aaab'), ([[['a', 4], ['a', 4]]], 'aaaaaaaa'), ([[['c', 1], ['a', 1], ['c', 3], ['a', 4]]], 'cacccaaaa')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
