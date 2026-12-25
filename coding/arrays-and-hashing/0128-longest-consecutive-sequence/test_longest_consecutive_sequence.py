import random

import pytest
from longest_consecutive_sequence import (
    longest_consecutive,
    longest_consecutive_brute,
    longest_consecutive_sort,
)


@pytest.mark.parametrize("solve", [longest_consecutive, longest_consecutive_brute, longest_consecutive_sort])
@pytest.mark.parametrize("nums, expected", [
    ([10, 5, 12, 3, 55, 30, 4, 11, 2], 4),
    ([1, 2, 2, 3], 3),
    ([-1, 0, 1], 3),
    ([7], 1),
    ([], 0),
])
def test_examples(solve, nums, expected):
    assert solve(nums) == expected


def test_approaches_agree():
    rng = random.Random(0)
    for _ in range(300):
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(0, 15))]
        assert longest_consecutive(nums) == longest_consecutive_brute(nums) == longest_consecutive_sort(nums)
