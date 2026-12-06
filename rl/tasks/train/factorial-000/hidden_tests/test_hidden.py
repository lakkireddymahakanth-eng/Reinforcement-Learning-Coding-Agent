import pytest
from solution import solve

CASES = [([0], 1), ([15], 1307674368000), ([12], 479001600), ([6], 720), ([4], 24), ([7], 5040), ([14], 87178291200), ([3], 6), ([13], 6227020800), ([8], 40320), ([9], 362880), ([2], 2), ([1], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
