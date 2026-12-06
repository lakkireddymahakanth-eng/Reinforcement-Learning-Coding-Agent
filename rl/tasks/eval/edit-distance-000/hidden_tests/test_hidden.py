import pytest
from solution import solve

CASES = [(['', 'abc'], 3), (['aa', 'bbcaab'], 4), (['', ''], 0), (['babbaca', 'b'], 6), (['c', 'ababbbb'], 7), (['bc', 'ab'], 2), (['c', 'ac'], 1), (['baa', 'cbcca'], 3), (['', 'ccccb'], 5), (['ca', 'ccbbab'], 4), (['b', 'b'], 0), (['acaca', 'bbbaabc'], 6), (['aacbaca', ''], 7)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
