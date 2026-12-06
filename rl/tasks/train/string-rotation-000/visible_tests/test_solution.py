import pytest
from solution import solve

CASES = [(['abcd', 'cdab'], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
