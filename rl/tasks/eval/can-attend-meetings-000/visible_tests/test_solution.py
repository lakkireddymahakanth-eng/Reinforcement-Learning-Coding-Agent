import pytest
from solution import solve

CASES = [([[(0, 10), (10, 20)]], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
