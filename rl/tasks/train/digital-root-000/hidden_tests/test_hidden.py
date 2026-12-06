import pytest
from solution import solve

CASES = [([0], 0), ([-85335], 6), ([11152], 1), ([34529], 5), ([-96514], 7), ([2137], 4), ([-25769], 2), ([-48045], 3), ([71856], 9), ([35891], 8), ([-60828], 6), ([95662], 1), ([-25295], 5)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
