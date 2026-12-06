import pytest
from solution import solve

CASES = [(['sky'], 'sky')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
