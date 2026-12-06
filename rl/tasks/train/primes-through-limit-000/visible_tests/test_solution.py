import pytest
from solution import solve

CASES = [([10], [2, 3, 5, 7])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
