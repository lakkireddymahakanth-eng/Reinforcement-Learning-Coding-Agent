import pytest
from solution import solve

CASES = [(['([)]'], False), (['((('], False), ([''], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
