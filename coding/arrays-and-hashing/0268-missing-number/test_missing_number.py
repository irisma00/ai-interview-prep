import random

import pytest
from missing_number import (
    missing_number,
    missing_number_brute,
    missing_number_set,
    missing_number_sort,
    missing_number_xor,
)


@pytest.mark.parametrize("solve", [
    missing_number, missing_number_brute, missing_number_set, missing_number_sort, missing_number_xor,
])
def test_every_position(solve):
    rng = random.Random(0)
    for n in range(1, 12):
        for missing in range(n + 1):
            nums = [x for x in range(n + 1) if x != missing]
            rng.shuffle(nums)
            assert solve(nums) == missing
