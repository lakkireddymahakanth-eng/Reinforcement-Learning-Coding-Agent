import pytest
from solution import solve

CASES = [([[]], []), ([['tan', 'eat', 'bat', 'tan', 'ate']], [['tan', 'tan'], ['eat', 'ate'], ['bat']]), ([['tan', 'nat', 'tea']], [['tan', 'nat'], ['tea']]), ([['tea', 'tea', 'eat', 'nat', 'ate']], [['tea', 'tea', 'eat', 'ate'], ['nat']]), ([['tea', 'eat']], [['tea', 'eat']]), ([['bat', 'bat', 'tan']], [['bat', 'bat'], ['tan']]), ([['ate', 'bat', 'eat', 'bat']], [['ate', 'eat'], ['bat', 'bat']]), ([['tan', 'tea', 'nat', 'ate', 'bat', 'tea', 'nat']], [['tan', 'nat', 'nat'], ['tea', 'ate', 'tea'], ['bat']]), ([['tan', 'nat', 'nat', 'ate', 'ate', 'ate', 'tan']], [['tan', 'nat', 'nat', 'tan'], ['ate', 'ate', 'ate']]), ([['tan', 'nat', 'nat', 'eat']], [['tan', 'nat', 'nat'], ['eat']]), ([['tan', 'nat', 'eat', 'ate', 'tea', 'tea', 'eat']], [['tan', 'nat'], ['eat', 'ate', 'tea', 'tea', 'eat']]), ([['tea', 'ate', 'tan', 'eat', 'nat', 'tan']], [['tea', 'ate', 'eat'], ['tan', 'nat', 'tan']]), ([['nat', 'eat', 'nat', 'ate', 'ate']], [['nat', 'nat'], ['eat', 'ate', 'ate']])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
