import pytest
from solution import solve

CASES = [([''], []), (['aaaaa'], [['a', 5]]), (['aabbbaab'], [['a', 2], ['b', 3], ['a', 2], ['b', 1]]), (['bbbbaabbb'], [['b', 4], ['a', 2], ['b', 3]]), (['bbaaab'], [['b', 2], ['a', 3], ['b', 1]]), (['a'], [['a', 1]]), (['baa'], [['b', 1], ['a', 2]]), (['aabbbba'], [['a', 2], ['b', 4], ['a', 1]]), (['baabaaa'], [['b', 1], ['a', 2], ['b', 1], ['a', 3]]), (['aabbabaa'], [['a', 2], ['b', 2], ['a', 1], ['b', 1], ['a', 2]]), (['aababaaba'], [['a', 2], ['b', 1], ['a', 1], ['b', 1], ['a', 2], ['b', 1], ['a', 1]]), (['bbaaabaaa'], [['b', 2], ['a', 3], ['b', 1], ['a', 3]]), (['abbaa'], [['a', 1], ['b', 2], ['a', 2]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
