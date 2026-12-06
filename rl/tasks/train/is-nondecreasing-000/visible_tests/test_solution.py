import pytest
from solution import solve

CASES = [([[1, 1, 2]], True), ([[9, 1, 7]], False), ([[8]], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
