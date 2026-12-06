import pytest
from solution import solve

CASES = [([0], 0), ([1529], 8), ([1592], 5), ([390], 4), ([159], 6), ([3007], 10), ([140], 3), ([4034], 7), ([3005], 9), ([1088], 2), ([2803], 8), ([1640], 5), ([284], 4)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
