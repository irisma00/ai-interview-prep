import os
import random

import pytest
from longest_common_prefix import (
    longest_common_prefix,
    longest_common_prefix_brute,
    longest_common_prefix_sorted,
)

ALL = [longest_common_prefix, longest_common_prefix_brute, longest_common_prefix_sorted]


@pytest.mark.parametrize("solve", ALL)
@pytest.mark.parametrize("strs, expected", [
    (["interview", "internet", "interval"], "inter"),
    (["cat", "dog"], ""),
    (["same", "same"], "same"),
    (["ab", "a"], "a"),
    (["", "abc"], ""),
    (["alone"], "alone"),
    ([], ""),
])
def test_examples(solve, strs, expected):
    assert solve(strs) == expected


@pytest.mark.parametrize("solve", ALL)
def test_random(solve):
    rng = random.Random(0)
    for _ in range(300):
        strs = ["".join(rng.choices("ab", k=rng.randint(0, 6))) for _ in range(rng.randint(1, 4))]
        assert solve(strs) == os.path.commonprefix(strs)
