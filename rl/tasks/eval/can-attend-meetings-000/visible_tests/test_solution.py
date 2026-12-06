import pytest
from solution import solve

CASES = [([[(0, 10), (10, 20)]], True), ([[(1, 4), (7, 11), (11, 13), (14, 15), (14, 16)]], False), ([[]], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
