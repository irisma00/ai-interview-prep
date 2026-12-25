import random
import statistics

import pytest
from median_of_two_sorted_arrays import find_median, find_median_kth, find_median_merge

ALL = [find_median, find_median_kth, find_median_merge]


@pytest.mark.parametrize("solve", ALL)
@pytest.mark.parametrize("a, b, expected", [
    ([1, 4], [3], 3.0), ([1, 2], [5, 8], 3.5), ([], [7], 7.0), ([1, 1], [1, 1], 1.0), ([9], [1, 2, 3], 2.5),
])
def test_examples(solve, a, b, expected):
    assert solve(a, b) == expected


@pytest.mark.parametrize("solve", ALL)
def test_random(solve):
    rng = random.Random(0)
    for _ in range(500):
        a = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 8)))
        b = sorted(rng.randint(-9, 9) for _ in range(rng.randint(1, 8)))
        assert solve(a, b) == statistics.median(a + b)
