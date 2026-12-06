import pytest
from solution import solve

CASES = [([[], 'first'], [{'id': 1, 'title': 'first', 'done': False}])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
