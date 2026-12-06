import pytest
from solution import solve

CASES = [([[1, 2, 3]], None)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
