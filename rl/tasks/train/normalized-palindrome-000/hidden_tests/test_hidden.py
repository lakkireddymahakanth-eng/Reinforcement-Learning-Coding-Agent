import pytest
from solution import solve

CASES = [(['race a car'], False), (['axx'], False), (['Bb'], True), ([',1ax'], False), (['aABbaA'], True), ([',cbczx'], False), ([' z'], True), ([' czy'], False), (['ab,,Bb,,BA'], True), (['AB Baby'], False), (['  '], True), (['a, babyx'], False), (['bBbB'], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
