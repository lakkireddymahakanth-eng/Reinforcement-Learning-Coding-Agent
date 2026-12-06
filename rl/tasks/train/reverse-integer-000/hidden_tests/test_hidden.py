import pytest
from solution import solve

CASES = [([0], 0), ([-4547], -7454), ([9807], 7089), ([-6085], -5806), ([-7465], -5647), ([4193], 3914), ([-8215], -5128), ([9904], 4099), ([-7592], -2957), ([1679], 9761), ([-5714], -4175), ([6066], 6606), ([8367], 7638)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
