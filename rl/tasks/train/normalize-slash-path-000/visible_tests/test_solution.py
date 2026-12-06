import pytest
from solution import solve

CASES = [(['a//./b/'], 'a/b')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
