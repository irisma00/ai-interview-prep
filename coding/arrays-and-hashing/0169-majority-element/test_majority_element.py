import random

import pytest
from majority_element import (
    majority_element,
    majority_element_brute,
    majority_element_counts,
    majority_element_sort,
)

ALL = [majority_element, majority_element_brute, majority_element_counts, majority_element_sort]


@pytest.mark.parametrize("solve", ALL)
def test_examples(solve):
    assert solve([4]) == 4
    assert solve([1, 6, 6]) == 6
    assert solve([5, 5, 1, 5, 2, 2, 5]) == 5


@pytest.mark.parametrize("solve", ALL)
def test_random(solve):
    rng = random.Random(0)
    for _ in range(200):
        n = rng.randint(1, 15)
        nums = [9] * (n // 2 + 1)
        nums += [rng.randint(0, 3) for _ in range(n - len(nums))]
        rng.shuffle(nums)
        assert solve(nums) == 9


@pytest.mark.parametrize("solve", [majority_element_brute, majority_element_counts])
def test_no_majority(solve):
    with pytest.raises(ValueError):
        solve([1, 2])
