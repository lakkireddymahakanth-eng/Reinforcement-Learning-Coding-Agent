import pytest
from solution import solve

CASES = [(['short', 8], 'short'), (['abcdef', 2], 'ab')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
