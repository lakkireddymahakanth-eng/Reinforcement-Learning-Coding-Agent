import pytest
from solution import solve

CASES = [([(2, 1)], False), ([[9, 6, 1, 2]], False), ([[]], True), ([[3, 7, 2]], False), ([[0, 1, 5, 5, 7, 7]], True), ([[0, 3, 0, 3, 0, 4]], False), ([[2, 2, 6, 7, 8, 9]], True), ([[3, 9, 4, 6]], False), ([[4, 4, 6]], True), ([[6, 4, 9, 8, 7, 8]], False), ([[2, 3, 5, 9]], True), ([[7, 6, 2, 4]], False), ([[7]], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
