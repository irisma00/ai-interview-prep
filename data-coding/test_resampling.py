import math
import random
import statistics

import pytest

import resampling as rs


def test_bootstrap_is_close_to_the_normal_interval():
    rng = random.Random(8)
    sample = [rng.gauss(50, 10) for _ in range(200)]
    center, error = statistics.fmean(sample), statistics.stdev(sample) / math.sqrt(200)
    low, high = rs.percentile_interval(sample, statistics.fmean, rounds=2000)
    assert low == pytest.approx(center - 1.96 * error, abs=0.3)
    assert high == pytest.approx(center + 1.96 * error, abs=0.3)
    narrow_low, narrow_high = rs.percentile_interval(sample, statistics.fmean, level=50, rounds=2000)
    assert low < narrow_low < narrow_high < high


def test_bootstrap_edges():
    assert rs.percentile_interval([4], statistics.fmean, rounds=100) == (4, 4)
    with pytest.raises(ValueError):
        rs.percentile_interval([], statistics.fmean)


@pytest.mark.parametrize("second", [[36, 39, 33, 40, 42, 37], [44, 40, 46, 39, 49, 42], [40, 48, 45]])
def test_random_and_exact_p_values_agree(second):
    first = [41, 38, 45, 50, 43, 47]
    gap, p = rs.permutation_test(first, second)
    assert gap == pytest.approx(abs(statistics.fmean(first) - statistics.fmean(second)))
    assert p == pytest.approx(rs.exact_permutation_test(first, second), abs=0.02)
    assert math.comb(12, 6) == 924


def test_permutation_edges():
    first, second = [1, 2], [1, 2]
    assert rs.permutation_test(first, second, rounds=100) == (0, 1)
    assert (first, second) == ([1, 2], [1, 2])
    assert rs.permutation_test([0] * 30, [1] * 30, rounds=100)[1] > 0
    with pytest.raises(ValueError):
        rs.permutation_test([], [1])


def test_significance():
    assert not rs.is_significant(0, 0, 50)
    assert not rs.is_significant(50, 50, 50)
    assert rs.is_significant(10, 30, 50)
    assert rs.is_significant(30, 10, 50)


@pytest.mark.parametrize("rates", [(0.2, 0.3), (0.1, 0.2), (0.5, 0.7)])
def test_formula_and_simulation_agree(rates):
    size = rs.size_by_formula(*rates)
    assert rs.power(*rates, size) == pytest.approx(0.8, abs=0.05)
    assert rs.power(rates[0], rates[0], size) == pytest.approx(0.05, abs=0.03)


def test_small_rise_needs_more_visitors():
    assert rs.power(0.2, 0.25, 300) == pytest.approx(0.3, abs=0.05)
