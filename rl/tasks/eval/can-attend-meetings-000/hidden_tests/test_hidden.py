import pytest
from solution import solve

CASES = [([[(0, 5), (4, 8)]], False)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
