"""Exact probabilities, random draws, and simulations with an error bar."""
import math
import random
import statistics
from bisect import bisect_right
from itertools import accumulate


def poisson_pmf(count, rate):
    """Chance of exactly `count` events. Needs rate > 0."""
    return math.exp(count * math.log(rate) - rate - math.lgamma(count + 1))


def poisson_check(counts, top=4):
    """Return variance / mean, and (count, observed share, expected share)."""
    rate = statistics.fmean(counts)
    if rate == 0:
        raise ValueError("no events")
    table = [(k, counts.count(k) / len(counts), poisson_pmf(k, rate))
             for k in range(top + 1)]
    return statistics.variance(counts) / rate, table


def choose(n, k):
    if k < 0 or k > n:
        return 0
    ways = 1
    for step in range(1, min(k, n - k) + 1):
        ways = ways * (n - step + 1) // step
    return ways


def binomial_pmf(successes, trials, p):
    if not 0 <= successes <= trials:
        return 0.0
    failures = trials - successes
    return choose(trials, successes) * p ** successes * (1 - p) ** failures


def binomial_pmf_logs(successes, trials, p):
    """Same result through logarithms, for large counts and 0 < p < 1."""
    if not 0 <= successes <= trials:
        return 0.0
    failures = trials - successes
    log_ways = (math.lgamma(trials + 1) - math.lgamma(successes + 1)
                - math.lgamma(failures + 1))
    return math.exp(log_ways + successes * math.log(p)
                    + failures * math.log1p(-p))


def draw_bernoulli(rng, p):
    return int(rng.random() < p)


def draw_binomial(rng, trials, p):
    return sum(draw_bernoulli(rng, p) for _ in range(trials))


def draw_exponential(rng, rate):
    share = rng.random()                    # from 0 up to, not including, 1
    return -math.log(1 - share) / rate


def draw_normal(rng, center, sd):
    while True:
        x, y = 2 * rng.random() - 1, 2 * rng.random() - 1
        r2 = x * x + y * y
        # keep points inside the unit circle
        if 0 < r2 < 1:
            return center + sd * x * math.sqrt(-2 * math.log(r2) / r2)


class WeightedPicker:
    def __init__(self, items, weights):
        if len(items) != len(weights) or min(weights, default=-1) < 0:
            raise ValueError("need one weight of at least 0 per item")
        self.items = items
        self.totals = list(accumulate(weights))
        if self.totals[-1] == 0:
            raise ValueError("at least one weight must be above 0")

    def pick(self, rng):
        target = rng.random() * self.totals[-1]
        return self.items[bisect_right(self.totals, target)]


def shuffled(items, rng):
    result = list(items)
    for last in range(len(result) - 1, 0, -1):
        other = rng.randrange(last + 1)
        result[last], result[other] = result[other], result[last]
    return result


def swap_with_any(items, picks):
    """The unfair version: place i trades with place picks[i]."""
    result = list(items)
    for spot, other in enumerate(picks):
        result[spot], result[other] = result[other], result[spot]
    return "".join(result)


def estimate_pi(points, seed=0):
    rng = random.Random(seed)
    in_circle = sum(math.hypot(rng.uniform(-1, 1), rng.uniform(-1, 1)) <= 1
                    for _ in range(points))
    return 4 * in_circle / points


def integrate(f, low, high, points=10_000, seed=0):
    """Return the estimated integral and its standard error."""
    rng = random.Random(seed)
    width = high - low
    heights = [f(rng.uniform(low, high)) for _ in range(points)]
    error = statistics.stdev(heights) / math.sqrt(points)
    return width * statistics.fmean(heights), abs(width) * error


def integrate_strips(f, low, high, strips=1_000, seed=0):
    rng = random.Random(seed)
    step = (high - low) / strips
    return step * sum(f(low + (i + rng.random()) * step)
                      for i in range(strips))


def has_shared_birthday(rng, people):
    days = [rng.randrange(365) for _ in range(people)]
    return len(set(days)) < people


def estimate_chance(event, trials=50_000, seed=0):
    """Share of trials in which event(rng) is true."""
    rng = random.Random(seed)
    return sum(event(rng) for _ in range(trials)) / trials


def shared_birthday_exact(people):
    return 1 - math.prod((365 - taken) / 365 for taken in range(people))


def deals_a_pair(rng):
    cards = rng.sample(range(52), 5)
    return len({card % 13 for card in cards}) < 5


def chance_with_interval(event, trials, seed=0):
    share = estimate_chance(event, trials, seed)
    margin = 1.96 * math.sqrt(share * (1 - share) / trials)
    return share, share - margin, share + margin


def coverage(event, truth, trials, seeds):
    """Share of seeds whose interval contains the true value."""
    inside = 0
    for seed in range(seeds):
        _, low, high = chance_with_interval(event, trials, seed)
        inside += low <= truth <= high
    return inside / seeds


def flips_until(pattern, rng):
    recent, flips = "", 0
    while recent != pattern:
        recent = (recent + rng.choice("HT"))[-len(pattern):]
        flips += 1
    return flips


def average_with_error(trial, runs=50_000, seed=0):
    rng = random.Random(seed)
    results = [trial(rng) for _ in range(runs)]
    error = statistics.stdev(results) / math.sqrt(runs)
    return statistics.fmean(results), error
