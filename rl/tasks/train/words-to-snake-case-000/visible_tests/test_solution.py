import pytest
from solution import solve

CASES = [(['Hello   World'], 'hello_world'), (['  node Code\ttree\ttask\tgreen  '], 'node_code_tree_task_green'), (['  sky \n '], 'sky')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
