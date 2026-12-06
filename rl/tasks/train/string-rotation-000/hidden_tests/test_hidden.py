import pytest
from solution import solve

CASES = [(['abc', 'acb'], False), (['bbdd', 'ddbb'], True), (['cbbacd', 'dbcddd'], False), (['cddcd', 'dcdcd'], True), (['b', 'a'], False), (['b', 'b'], True), (['dba', 'abb'], False), (['a', 'a'], True), (['dbbcddd', 'ddcadca'], False), (['aa', 'aa'], True), (['cbaaaac', 'aaccdbd'], False), (['cdba', 'cdba'], True), (['ccabd', 'dabcd'], False)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
