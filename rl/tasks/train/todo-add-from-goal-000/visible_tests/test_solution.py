import pytest
from solution import solve

CASES = [([[{'id': 1, 'title': 'old-0', 'done': False}, {'id': 2, 'title': 'done', 'done': True}], 'new-0'], [{'id': 1, 'title': 'old-0', 'done': False}, {'id': 2, 'title': 'done', 'done': True}, {'id': 3, 'title': 'new-0', 'done': False}]), ([[{'id': 1, 'title': 't41', 'done': False}], 'new-28'], [{'id': 1, 'title': 't41', 'done': False}, {'id': 2, 'title': 'new-28', 'done': False}]), ([[{'id': 1, 'title': 't82', 'done': True}, {'id': 2, 'title': 't19', 'done': True}], 'new-94'], [{'id': 1, 'title': 't82', 'done': True}, {'id': 2, 'title': 't19', 'done': True}, {'id': 3, 'title': 'new-94', 'done': False}])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
