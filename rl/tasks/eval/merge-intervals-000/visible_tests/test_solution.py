import pytest
from solution import solve

CASES = [([[[4, 7], [0, 2], [1, 5]]], [[0, 7]]), ([[[15, 17], [19, 20], [6, 10], [19, 24], [17, 20]]], [[6, 10], [15, 24]]), ([[[7, 12], [19, 24], [8, 11], [17, 21]]], [[7, 12], [17, 24]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
