import pytest
from solution import solve

CASES = [(['babad'], 3), (['a'], 1), (['aaababa'], 5)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
