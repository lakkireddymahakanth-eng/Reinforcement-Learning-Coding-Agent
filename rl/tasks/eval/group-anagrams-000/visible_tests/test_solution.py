import pytest
from solution import solve

CASES = [([['eat', 'tea', 'tan', 'ate', 'nat', 'bat']], [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]), ([['nat', 'tan', 'eat', 'nat', 'tan', 'tan']], [['nat', 'tan', 'nat', 'tan', 'tan'], ['eat']]), ([['bat', 'tan', 'nat']], [['bat'], ['tan', 'nat']])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
