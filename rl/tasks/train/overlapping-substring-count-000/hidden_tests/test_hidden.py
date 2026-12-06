import pytest
from solution import solve

CASES = [(['abc', 'x'], 0), (['aabbbaabb', 'b'], 5), (['aababbabab', 'aa'], 1), (['baabaaa', 'bbb'], 0), (['abbbb', 'b'], 4), (['bbbbbbb', 'b'], 7), (['aabab', 'a'], 3), (['aabb', 'b'], 2), (['bbaabbbaaa', 'b'], 5), (['bbabab', 'bba'], 1), (['bbb', 'ba'], 0), (['aaabbbbaaa', 'b'], 4), (['bababbbba', 'bb'], 3)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
