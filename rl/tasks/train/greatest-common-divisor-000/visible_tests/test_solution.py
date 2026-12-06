import pytest
from solution import solve

CASES = [([54, 24], 6), ([-39, 26], 13), ([28, 35], 7)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
