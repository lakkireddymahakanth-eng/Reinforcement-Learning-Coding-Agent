import pytest
from solution import solve

CASES = [([[{'id': 1, 'title': 'old-0', 'done': False}, {'id': 2, 'title': 'done', 'done': True}], 'new-0'], [{'id': 1, 'title': 'old-0', 'done': False}, {'id': 2, 'title': 'done', 'done': True}, {'id': 3, 'title': 'new-0', 'done': False}])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
