import pytest
from solution import solve

CASES = [(['swiss'], 'w')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
