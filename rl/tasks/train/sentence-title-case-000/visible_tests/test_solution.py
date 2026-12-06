import pytest
from solution import solve

CASES = [(['hELLO world'], 'Hello World'), (['RED bLUE TEA DATA'], 'Red Blue Tea Data'), (['TASK ATE RED TAN'], 'Task Ate Red Tan')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
