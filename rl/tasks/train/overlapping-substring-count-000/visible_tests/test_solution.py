import pytest
from solution import solve

CASES = [(['aaaa', 'aa'], 3), (['ababaabbab', 'ba'], 3), (['ababbbaaab', 'bb'], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
