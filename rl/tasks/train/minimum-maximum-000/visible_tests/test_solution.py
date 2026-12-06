import pytest
from solution import solve

CASES = [([[2, -1, 7]], (-1, 7))]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
