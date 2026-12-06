import pytest
from solution import solve

CASES = [(['ace', 'abcde'], True), (['bb', 'babae'], True), (['bab', 'ca'], False)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
