import pytest
from solution import solve

CASES = [(['cbbd'], 2), (['abbaaaabba'], 10), (['aaaaaa'], 6), (['bbbaa'], 3), (['aabaaabaaa'], 9), (['aaabaaaabb'], 7), (['baaaaaabba'], 8), (['bbbaab'], 4), (['baa'], 2), (['ba'], 1), (['bababb'], 5), (['baaaaaa'], 6), (['aba'], 3)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
