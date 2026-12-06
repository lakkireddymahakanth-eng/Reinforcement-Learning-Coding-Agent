import pytest
from solution import solve

CASES = [([[1, 2], ['a', 'b', 'c']], [1, 'a', 2, 'b', 'c']), ([[4, -4, -7, -5, 8], ['a', 'c', 'a']], [4, 'a', -4, 'c', -7, 'a', -5, 8]), ([[-3, -1], ['b', 'b', 'b', 'a']], [-3, 'b', -1, 'b', 'b', 'a'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
