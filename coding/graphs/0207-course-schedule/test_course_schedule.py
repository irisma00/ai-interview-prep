import random
from itertools import permutations

import pytest
from course_schedule import can_finish, can_finish_kahn


@pytest.mark.parametrize("solve", [can_finish, can_finish_kahn])
@pytest.mark.parametrize("n, pairs, expected", [
    (3, [[1, 0], [2, 1]], True),
    (2, [[0, 1], [1, 0]], False),
    (5, [[1, 4], [2, 4], [0, 1], [0, 2]], True),  # a shared prerequisite is not a cycle
    (5, [[1, 4], [2, 4], [0, 1], [0, 2], [4, 0]], False),
    (1, [], True),
    (3, [[1, 1]], False),
])
def test_examples(solve, n, pairs, expected):
    assert solve(n, pairs) is expected


@pytest.mark.parametrize("solve", [can_finish, can_finish_kahn])
def test_matches_all_orders(solve):
    rng = random.Random(0)
    for _ in range(150):
        n = rng.randint(1, 5)
        pairs = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 5))]
        possible = any(all(order.index(b) < order.index(a) for a, b in pairs) for order in permutations(range(n)))
        assert solve(n, pairs) is possible
