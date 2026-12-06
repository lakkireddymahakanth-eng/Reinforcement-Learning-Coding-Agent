import pytest
from solution import solve

CASES = [([0], 0), ([4], 3), ([11], 89), ([10], 55), ([8], 21), ([9], 34), ([24], 46368), ([18], 2584), ([23], 28657), ([22], 17711), ([21], 10946), ([20], 6765), ([3], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
