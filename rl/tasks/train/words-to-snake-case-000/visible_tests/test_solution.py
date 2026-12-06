import pytest
from solution import solve

CASES = [(['Hello   World'], 'hello_world')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
