import pytest
from solution import solve

CASES = [([0], 1), ([11], 144), ([15], 987), ([22], 28657), ([9], 55), ([21], 17711), ([19], 6765), ([28], 514229), ([29], 832040), ([5], 8), ([7], 21), ([12], 233), ([30], 1346269)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
