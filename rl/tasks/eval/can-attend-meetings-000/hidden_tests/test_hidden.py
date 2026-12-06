import pytest
from solution import solve

CASES = [([[(0, 5), (4, 8)]], False), ([[(1, 5), (1, 4)]], False), ([[(13, 14), (0, 1), (7, 11), (2, 5)]], True), ([[(3, 5), (3, 6)]], False), ([[(8, 11), (13, 16), (2, 5)]], True), ([[(2, 3), (7, 11), (7, 12), (14, 18), (18, 20), (4, 6)]], False), ([[(14, 17), (10, 11), (1, 2), (6, 10), (2, 3)]], True), ([[(19, 20), (5, 9), (11, 14), (5, 8), (2, 3), (15, 18)]], False), ([[(10, 13), (2, 3), (5, 9), (4, 5)]], True), ([[(1, 3), (1, 4)]], False), ([[(7, 11), (2, 4)]], True), ([[(6, 8), (1, 3), (9, 10), (3, 4), (3, 5)]], False), ([[(3, 4), (5, 7)]], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
