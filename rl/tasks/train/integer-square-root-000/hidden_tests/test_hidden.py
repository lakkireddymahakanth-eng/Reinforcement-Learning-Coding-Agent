import pytest
from solution import solve

CASES = [([0], 0), ([540502], 735), ([369042], 607), ([6], 2), ([615507], 784), ([14286], 119), ([637175], 798), ([567387], 753), ([202426], 449), ([131391], 362), ([382579], 618), ([960870], 980), ([180822], 425)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
