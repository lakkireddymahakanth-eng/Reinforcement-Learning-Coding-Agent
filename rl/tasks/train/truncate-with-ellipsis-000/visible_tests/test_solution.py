import pytest
from solution import solve

CASES = [(['abcdef', 4], 'a...')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
