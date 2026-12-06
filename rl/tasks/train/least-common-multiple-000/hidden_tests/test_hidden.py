import pytest
from solution import solve

CASES = [([0, 9], 0), ([9, -2], 18), ([15, 18], 90), ([19, 6], 114), ([-8, 15], 120), ([-19, 18], 342), ([-2, 5], 10), ([-2, -19], 38), ([-13, 10], 130), ([-12, -6], 12), ([17, 18], 306), ([2, -4], 4), ([20, 19], 380)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
