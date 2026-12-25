import random

import pytest
from container_with_most_water import max_area, max_area_brute


@pytest.mark.parametrize("solve", [max_area, max_area_brute])
@pytest.mark.parametrize("height, expected", [
    ([2, 7, 3, 6], 12), ([3, 5], 3), ([0, 5], 0), ([4, 4, 4, 4], 12),
])
def test_examples(solve, height, expected):
    assert solve(height) == expected


def test_matches_brute_force():
    rng = random.Random(0)
    for _ in range(300):
        height = [rng.randint(0, 10) for _ in range(rng.randint(2, 12))]
        assert max_area(height) == max_area_brute(height)
