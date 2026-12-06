import pytest
from solution import solve

CASES = [([1], 0), ([56], 64), ([99], 57), ([66], 78), ([69], 27), ([27], 13), ([85], 23), ([14], 10), ([18], 21), ([50], 43), ([96], 156), ([100], 117), ([22], 14)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
