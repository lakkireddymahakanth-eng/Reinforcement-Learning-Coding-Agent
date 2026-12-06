import pytest
from solution import solve

CASES = [(['abcabcbb'], 3)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
