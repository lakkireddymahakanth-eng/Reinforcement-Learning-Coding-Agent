import pytest
from solution import solve

CASES = [([0], False), ([78], False), ([4096], True), ([48], False), ([32], True), ([253], False), ([16], True), ([112], False), ([128], True), ([25], False), ([2], True), ([183], False), ([8], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
