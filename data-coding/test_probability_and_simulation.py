import math
import random
import statistics
from collections import Counter

import pytest

import probability_and_simulation as ps

N = 50_000


def test_choose():
    for n in range(15):
        for k in range(-1, n + 3):
            assert ps.choose(n, k) == (math.comb(n, k) if k >= 0 else 0)


@pytest.mark.parametrize("pmf", [ps.binomial_pmf, ps.binomial_pmf_logs])
@pytest.mark.parametrize("n, p", [(1, 0.3), (6, 0.25), (25, 0.9)])
def test_pmf_has_the_right_total_mean_and_variance(pmf, n, p):
    probs = [pmf(k, n, p) for k in range(n + 1)]
    center = sum(k * q for k, q in enumerate(probs))
    assert sum(probs) == pytest.approx(1)
    assert center == pytest.approx(n * p)
    assert sum((k - center) ** 2 * q for k, q in enumerate(probs)) == pytest.approx(n * p * (1 - p))
    assert pmf(-1, n, p) == pmf(n + 1, n, p) == 0


def test_direct_pmf_edges():
    assert ps.binomial_pmf(0, 5, 0) == ps.binomial_pmf(5, 5, 1) == 1
    with pytest.raises(OverflowError):
        ps.binomial_pmf(1000, 2000, 0.5)


def test_log_pmf_for_large_counts():
    exact = math.comb(2000, 1000) / 2 ** 2000
    assert ps.binomial_pmf_logs(1000, 2000, 0.5) == pytest.approx(exact, rel=1e-9)
    assert sum(ps.binomial_pmf_logs(k, 2000, 0.5) for k in range(2001)) == pytest.approx(1)


@pytest.mark.parametrize("draw, center, var", [
    (lambda rng: ps.draw_bernoulli(rng, 0.7), 0.7, 0.21),
    (lambda rng: ps.draw_binomial(rng, 6, 0.25), 1.5, 1.125),
    (lambda rng: ps.draw_exponential(rng, 0.2), 5, 25),
    (lambda rng: ps.draw_normal(rng, 170, 5), 170, 25),
])
def test_samplers_match_theory(draw, center, var):
    rng = random.Random(1)
    values = [draw(rng) for _ in range(N)]
    assert abs(statistics.fmean(values) - center) < 5 * math.sqrt(var / N)
    assert statistics.pvariance(values) == pytest.approx(var, rel=0.05)


def test_normal_shares():
    rng = random.Random(2)
    values = [ps.draw_normal(rng, 0, 1) for _ in range(N)]
    for width in (1, 2, 3):
        expected = 2 * statistics.NormalDist().cdf(width) - 1
        assert sum(abs(v) < width for v in values) / N == pytest.approx(expected, abs=0.01)


def test_estimate_pi():
    q = math.pi / 4
    spread = 4 * math.sqrt(q * (1 - q))
    assert round(spread, 2) == 1.64
    assert abs(ps.estimate_pi(100_000, seed=3) - math.pi) < 5 * spread / math.sqrt(100_000)


def test_shared_birthday():
    assert ps.shared_birthday_exact(1) == 0
    assert ps.shared_birthday_exact(2) == pytest.approx(1 / 365)
    assert ps.shared_birthday_exact(366) == 1
    assert ps.estimate_chance(lambda rng: ps.has_shared_birthday(rng, 366), trials=20) == 1
    for people in (10, 30, 40):
        share = ps.estimate_chance(lambda rng: ps.has_shared_birthday(rng, people), trials=20_000)
        assert share == pytest.approx(ps.shared_birthday_exact(people), abs=0.02)


def test_interval():
    exact = 1 - math.comb(13, 5) * 4 ** 5 / math.comb(52, 5)
    assert exact == pytest.approx(1 - 48 / 51 * 44 / 50 * 40 / 49 * 36 / 48)
    assert round(exact, 4) == 0.4929
    share, low, high = ps.chance_with_interval(ps.deals_a_pair, 20_000, seed=4)
    assert abs(share - exact) < 5 * math.sqrt(exact * (1 - exact) / 20_000)
    assert high - low == pytest.approx(2 * 1.96 * math.sqrt(share * (1 - share) / 20_000))
    assert ps.chance_with_interval(lambda rng: False, 10) == (0, 0, 0)
    assert round(1.96 ** 2 * exact * (1 - exact) / 0.01 ** 2, -2) == 9600


@pytest.mark.parametrize("pattern, expected", [("HT", 4), ("HTH", 10), ("HHT", 8), ("HTT", 8)])
def test_flips_until(pattern, expected):
    average, error = ps.average_with_error(lambda rng: ps.flips_until(pattern, rng), runs=20_000, seed=5)
    assert abs(average - expected) < 5 * error


def test_about_half_of_the_runs_need_at_most_8_flips():
    rng = random.Random(6)
    assert statistics.median(ps.flips_until("HTH", rng) for _ in range(20_001)) == 8


def test_poisson():
    probs = [ps.poisson_pmf(k, 1.5) for k in range(60)]
    assert sum(probs) == pytest.approx(1)
    assert sum(k * p for k, p in enumerate(probs)) == pytest.approx(1.5)
    assert round(1 / sum(probs[8:]), -3) == 6000
    ratio, table = ps.poisson_check([0, 2, 0, 2], top=2)
    assert ratio == pytest.approx(4 / 3)
    assert [share for _, share, _ in table] == [0.5, 0, 0.5]
    with pytest.raises(ValueError):
        ps.poisson_check([0, 0])


def test_noise_of_the_poisson_ratio():
    rng, ratios = random.Random(0), []
    limits = [sum(ps.poisson_pmf(k, 1.5) for k in range(top + 1)) for top in range(40)]
    for _ in range(5_000):
        counts = [sum(limit < u for limit in limits) for u in (rng.random() for _ in range(20))]
        ratios.append(statistics.variance(counts) / statistics.fmean(counts))
    assert sum(0.5 < ratio < 1.7 for ratio in ratios) / 5_000 == pytest.approx(0.95, abs=0.015)


def test_weighted_picker():
    picker = ps.WeightedPicker("abcd", [0, 1, 0, 3])
    rng = random.Random(9)
    picks = [picker.pick(rng) for _ in range(N)]
    assert set(picks) == {"b", "d"}
    assert picks.count("d") / N == pytest.approx(0.75, abs=0.01)

    class Zero:
        def random(self):
            return 0.0
    assert picker.pick(Zero()) == "b"
    for items, weights in (("ab", [1]), ("ab", [1, -1]), ("ab", [0, 0]), ("", [])):
        with pytest.raises(ValueError):
            ps.WeightedPicker(items, weights)


def test_shuffle_is_fair():
    rng, items = random.Random(11), list("abc")
    tally = Counter("".join(ps.shuffled(items, rng)) for _ in range(60_000))
    assert len(tally) == 6 and items == list("abc")
    assert all(abs(count - 10_000) < 5 * 91.3 for count in tally.values())
    assert ps.shuffled([], rng) == [] and ps.shuffled([1], rng) == [1]


def test_integrals():
    for f, low, high, exact in ((lambda x: x * x, 0, 3, 9), (math.sin, 0, math.pi, 2), (lambda x: x, 2, 0, -2)):
        area, error = ps.integrate(f, low, high, seed=12)
        assert abs(area - exact) < 5 * error
        assert ps.integrate_strips(f, low, high, seed=12) == pytest.approx(exact, abs=0.001)


def test_typical_error_of_1000_points():
    _, error = ps.integrate(lambda x: math.exp(-x * x), 0, 1, points=1_000)
    assert round(error, 3) == 0.006
