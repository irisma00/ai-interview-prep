import random

import pytest
from last_day_to_cross import latest_day_binary_search, latest_day_brute, latest_day_to_cross

ALL = [latest_day_to_cross, latest_day_binary_search, latest_day_brute]


@pytest.mark.parametrize("solve", ALL)
@pytest.mark.parametrize("rows, cols, cells, expected", [
    (2, 2, [[1, 1], [1, 2], [2, 1], [2, 2]], 1),
    (2, 2, [[2, 1], [1, 2], [2, 2], [1, 1]], 1),
    (3, 1, [[2, 1], [1, 1], [3, 1]], 0),
])
def test_examples(solve, rows, cols, cells, expected):
    assert solve(rows, cols, cells) == expected


def test_approaches_agree():
    rng = random.Random(0)
    for _ in range(300):
        rows, cols = rng.randint(2, 5), rng.randint(1, 5)
        cells = [[r, c] for r in range(1, rows + 1) for c in range(1, cols + 1)]
        rng.shuffle(cells)
        assert len({solve(rows, cols, cells) for solve in ALL}) == 1
