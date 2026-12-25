import random

import pytest
from swim_in_rising_water import swim_binary_search, swim_brute, swim_in_water, swim_union_find

ALL = [swim_in_water, swim_binary_search, swim_union_find, swim_brute]


@pytest.mark.parametrize("solve", ALL)
@pytest.mark.parametrize("grid, expected", [
    ([[0]], 0),
    ([[0, 3], [1, 2]], 2),
    ([[3, 0], [1, 2]], 3),  # the start cell can be the highest
    ([[0, 1, 2], [8, 7, 3], [6, 5, 4]], 4),
])
def test_examples(solve, grid, expected):
    assert solve(grid) == expected


def test_approaches_agree():
    rng = random.Random(0)
    for _ in range(200):
        n = rng.randint(1, 5)
        heights = list(range(n * n))
        rng.shuffle(heights)
        grid = [heights[i * n:(i + 1) * n] for i in range(n)]
        assert len({solve(grid) for solve in ALL}) == 1
