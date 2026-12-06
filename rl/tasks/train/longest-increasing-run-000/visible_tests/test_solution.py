import pytest
from solution import solve

CASES = [([[1, 2, 2, 3, 4]], 3)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
