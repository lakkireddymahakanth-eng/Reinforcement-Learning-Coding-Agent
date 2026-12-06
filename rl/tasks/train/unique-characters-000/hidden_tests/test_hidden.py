import pytest
from solution import solve

CASES = [([''], ''), (['ddac'], 'dac'), (['bcdbbaadd'], 'bcda'), (['acbabacdac'], 'acbd'), (['bbbbbb'], 'b'), (['cbbbbc'], 'cb'), (['bcbbb'], 'bc'), (['bbcbaababd'], 'bcad'), (['caacad'], 'cad'), (['dbad'], 'dba'), (['ddcaa'], 'dca'), (['caac'], 'ca'), (['bbca'], 'bca')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
