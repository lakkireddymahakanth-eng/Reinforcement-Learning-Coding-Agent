import pytest
from solution import solve

CASES = [([1], False), ([66], False), ([97], True), ([123], False), ([167], True), ([88], False), ([31], True), ([129], False), ([191], True), ([171], False), ([151], True), ([154], False), ([47], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
