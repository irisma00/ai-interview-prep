"""Intervals, tests and sample sizes from repeated random draws."""
import math
import random
from itertools import combinations

from descriptive_stats import percentile


def mean_gap(first, second):
    return abs(sum(first) / len(first) - sum(second) / len(second))


def permutation_test(first, second, rounds=10_000, seed=0):
    """Return the gap between the means and its two-sided p-value."""
    if not first or not second:
        raise ValueError("both groups need data")
    gap = mean_gap(first, second)
    cards = [*first, *second]
    rng = random.Random(seed)
    as_large = 1                                # the real split counts as one
    for _ in range(rounds):
        rng.shuffle(cards)
        fake_gap = mean_gap(cards[:len(first)], cards[len(first):])
        # equal gaps count, despite rounding
        as_large += fake_gap > gap - 1e-9
    return gap, as_large / (rounds + 1)


def exact_permutation_test(first, second):
    """Same p-value from every possible split. Only for small groups."""
    gap, cards = mean_gap(first, second), [*first, *second]
    splits = as_large = 0
    for chosen in combinations(range(len(cards)), len(first)):
        picked = set(chosen)
        left = [cards[i] for i in chosen]
        right = [card for i, card in enumerate(cards) if i not in picked]
        splits += 1
        as_large += mean_gap(left, right) > gap - 1e-9
    return as_large / splits


def percentile_interval(sample, statistic, level=95, rounds=10_000, seed=0):
    if not sample:
        raise ValueError("no data")
    rng = random.Random(seed)
    results = [statistic(rng.choices(sample, k=len(sample)))
               for _ in range(rounds)]
    tail = (100 - level) / 2
    return percentile(results, tail), percentile(results, 100 - tail)


def is_significant(wins_a, wins_b, size):
    """Two-sided z-test for two shares, at the 5% level."""
    pooled = (wins_a + wins_b) / (2 * size)
    error = math.sqrt(2 * pooled * (1 - pooled) / size)
    return abs(wins_a - wins_b) / size > 1.96 * error


def power(rate_a, rate_b, size, rounds=1_000, seed=0):
    """Share of simulated tests that report a difference."""
    rng = random.Random(seed)
    found = 0
    for _ in range(rounds):
        wins_a = sum(rng.random() < rate_a for _ in range(size))
        wins_b = sum(rng.random() < rate_b for _ in range(size))
        found += is_significant(wins_a, wins_b, size)
    return found / rounds


def size_by_formula(rate_a, rate_b):
    """Visitors per group for 80% power at the 5% level."""
    noise = rate_a * (1 - rate_a) + rate_b * (1 - rate_b)
    return math.ceil((1.96 + 0.8416) ** 2 * noise / (rate_a - rate_b) ** 2)
