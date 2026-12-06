import pytest
from solution import solve

CASES = [(['a bb a'], {'a': 1, 'bb': 2}), ([' tan \n nat  ate data '], {'tan': 3, 'nat': 3, 'ate': 3, 'data': 4}), (['  love  green tea task \n '], {'love': 4, 'green': 5, 'tea': 3, 'task': 4})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
