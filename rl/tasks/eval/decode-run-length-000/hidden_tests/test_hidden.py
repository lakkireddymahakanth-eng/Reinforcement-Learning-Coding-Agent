import pytest
from solution import solve

CASES = [([[]], ''), ([[['c', 2], ['b', 3], ['a', 3], ['a', 3]]], 'ccbbbaaaaaa'), ([[['a', 2], ['c', 3], ['a', 1]]], 'aaccca'), ([[['c', 2], ['a', 2], ['a', 3], ['b', 3]]], 'ccaaaaabbb'), ([[['a', 2], ['b', 2], ['c', 2]]], 'aabbcc'), ([[['b', 3]]], 'bbb'), ([[['c', 4], ['c', 1], ['b', 4]]], 'cccccbbbb'), ([[['a', 4], ['b', 3], ['c', 1], ['a', 1]]], 'aaaabbbca'), ([[['c', 1], ['b', 1], ['b', 4], ['a', 4]]], 'cbbbbbaaaa'), ([[['a', 2]]], 'aa'), ([[['c', 2], ['b', 1], ['c', 1], ['b', 2]]], 'ccbcbb'), ([[['c', 1], ['a', 4], ['a', 2], ['c', 4]]], 'caaaaaacccc'), ([[['c', 2], ['a', 3], ['c', 1], ['a', 4]]], 'ccaaacaaaa')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
