import pytest
from solution import solve

CASES = [([[0, 0, 2], [-2, 0, 1]], [-2, 0, 0, 0, 1, 2])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
