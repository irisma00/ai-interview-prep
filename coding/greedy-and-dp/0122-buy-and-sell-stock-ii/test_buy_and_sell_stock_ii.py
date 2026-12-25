import random

import pytest
from buy_and_sell_stock_ii import max_profit, max_profit_brute, max_profit_memo, max_profit_states

ALL = [max_profit, max_profit_brute, max_profit_memo, max_profit_states]


@pytest.mark.parametrize("solve", ALL)
@pytest.mark.parametrize("prices, expected", [
    ([3, 8, 2, 6], 9), ([1, 2, 3], 2), ([9, 5, 1], 0), ([4], 0), ([2, 2], 0),
])
def test_examples(solve, prices, expected):
    assert solve(prices) == expected


def test_approaches_agree():
    rng = random.Random(0)
    for _ in range(200):
        prices = [rng.randint(0, 9) for _ in range(rng.randint(1, 9))]
        assert len({solve(prices) for solve in ALL}) == 1
