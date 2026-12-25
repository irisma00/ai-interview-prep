import math
import random
import statistics
from fractions import Fraction

import numpy as np
import pytest

import descriptive_stats as ds

RNG = random.Random(21)
SAMPLES = [[8], [6, -1], [4, 4, 4], [9, 7, 5, 3], [2, 2, 2, 8, 9]] + [
    [RNG.randint(-15, 15) for _ in range(RNG.randint(2, 25))] for _ in range(30)
]


@pytest.mark.parametrize("values", SAMPLES)
def test_center_and_spread(values):
    assert ds.mean(values) == pytest.approx(statistics.mean(values))
    assert ds.mean_of_stream(iter(values)) == pytest.approx(statistics.mean(values))
    for ddof in (0, 1):
        if len(values) > ddof:
            var, sd = np.var(values, ddof=ddof), np.std(values, ddof=ddof)
            assert ds.variance(values, ddof) == pytest.approx(var)
            assert ds.std(values, ddof) == pytest.approx(sd)
            assert ds.variance_with_loops(values, ddof) == pytest.approx(var)


@pytest.mark.parametrize("values", SAMPLES)
def test_order_statistics(values):
    before = values[:]
    assert ds.median(values) == statistics.median(values)
    assert ds.merge_sort(values) == sorted(values)
    assert [ds.kth_smallest(values, k) for k in range(len(values))] == sorted(values)
    for q in (0, 5, 25, 50, 62.5, 99, 100):
        assert ds.percentile(values, q) == pytest.approx(np.percentile(values, q))
    assert values == before


@pytest.mark.parametrize("values", SAMPLES)
def test_modes(values):
    assert ds.modes(values) == statistics.multimode(values)
    assert sorted(ds.modes_one_loop(values)) == sorted(ds.modes(values))


def test_merge_sort_is_stable():
    assert [type(v) for v in ds.merge_sort([1, 0, 1.0, True])] == [int, int, float, bool]


@pytest.mark.parametrize("call", [
    ds.mean, ds.mean_of_stream, ds.median, ds.variance, ds.std, ds.variance_with_loops,
    lambda v: ds.variance(v, 0), lambda v: ds.percentile(v, 50),
    lambda v: ds.histogram(v, 3),
])
def test_empty_input_raises(call):
    with pytest.raises(ValueError):
        call([])


def test_other_edges():
    assert ds.modes([]) == ds.modes_one_loop([]) == ds.merge_sort([]) == []
    for call in (lambda: ds.variance([1]), lambda: ds.variance_with_loops([1]), lambda: ds.histogram([1, 2], 0),
                 lambda: ds.percentile([1, 2], 101), lambda: ds.kth_smallest([1, 2], 2)):
        with pytest.raises(ValueError):
            call()


@pytest.mark.parametrize("bins", [1, 3, 7])
def test_histogram_matches_numpy(bins):
    rng = random.Random(bins)
    values = [rng.gauss(0, 5) for _ in range(500)]
    edges, counts = ds.histogram(values, bins)
    expected, expected_edges = np.histogram(values, bins)
    assert counts == expected.tolist()
    assert edges == pytest.approx(expected_edges)
    with pytest.raises(ValueError):
        ds.histogram([3, 3], bins)


@pytest.mark.parametrize("seed", range(50))
def test_histogram_is_exact_for_whole_numbers(seed):
    rng = random.Random(seed)
    values, bins = [0, 100] + [rng.randint(0, 100) for _ in range(20)], rng.randint(1, 40)
    expected = [0] * bins
    for value in values:
        expected[min(math.floor(Fraction(value, 100) * bins), bins - 1)] += 1
    assert ds.histogram(values, bins)[1] == expected


def test_histogram_value_on_an_inner_edge():
    assert ds.histogram([0, 15, 22], 22)[1].index(1, 1) == 15
