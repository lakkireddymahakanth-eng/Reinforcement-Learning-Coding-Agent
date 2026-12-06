import pytest
from solution import solve

CASES = [([-502], 7), ([79884], 36), ([8311], 13)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
