import math
import random
import statistics
from collections import Counter

import pytest

import streaming as st

RNG = random.Random(21)
SAMPLES = [[8], [6, -1], [4, 4, 4], [2, 2, 2, 8, 9]] + [
    [RNG.randint(-15, 15) for _ in range(RNG.randint(2, 25))] for _ in range(20)
]


@pytest.mark.parametrize("values", SAMPLES)
def test_stream_median(values):
    stream = st.StreamMedian()
    for count, value in enumerate(values, start=1):
        stream.add(value)
        assert stream.current() == statistics.median(values[:count])


def running(values):
    stats = st.RunningStats()
    for value in values:
        stats.add(value)
    return stats


@pytest.mark.parametrize("values", SAMPLES)
def test_running_stats(values):
    stats = running(values)
    assert stats.mean == pytest.approx(statistics.mean(values))
    assert stats.variance(0) == pytest.approx(statistics.pvariance(values))
    for cut in range(len(values) + 1):
        both = running(values[:cut]).merge(running(values[cut:]))
        assert both.count == len(values)
        assert both.mean == pytest.approx(stats.mean)
        assert both.squares == pytest.approx(stats.squares)


def test_running_stats_keep_precision():
    assert running([1e9 + v for v in (12, 15, 11, 18)]).variance(0) == pytest.approx(7.5)


def test_empty_summaries():
    assert st.RunningStats().merge(st.RunningStats()).count == 0
    for call in (st.StreamMedian().current, st.RunningStats().variance, running([1]).variance):
        with pytest.raises(ValueError):
            call()


def test_smooth():
    values = [5, -2, 8, 8, 1]
    assert st.smooth(values, 1) == values
    assert st.smooth([3] * 5, 0.2) == [3] * 5
    assert st.smooth_from_zero([3] * 5, 0.2) == pytest.approx([3] * 5)
    assert st.smooth([], 0.5) == st.smooth_from_zero([], 0.5) == []
    # five readings after a lasting jump: about 76% is visible
    assert round(st.smooth([0, 1, 1, 1, 1, 1], 0.25)[-1], 2) == 0.76
    # corrected values are weighted means with weights (1 - w) ** age
    weights = [0.75 ** age for age in range(4, -1, -1)]
    expected = sum(w * v for w, v in zip(weights, values)) / sum(weights)
    assert st.smooth_from_zero(values, 0.25)[-1] == pytest.approx(expected)
    for weight in (0, 1.1):
        with pytest.raises(ValueError):
            st.smooth(values, weight)
        with pytest.raises(ValueError):
            st.smooth_from_zero(values, weight)


@pytest.mark.parametrize("k", [1, 2, 4])
def test_reservoir_is_fair(k):
    rng, runs = random.Random(k), 20_000
    tally = Counter()
    for _ in range(runs):
        sample = st.reservoir_sample(iter(range(6)), k, rng)
        assert len(set(sample)) == k
        tally.update(sample)
    share = k / 6
    for item in range(6):
        assert abs(tally[item] / runs - share) < 5 * math.sqrt(share * (1 - share) / runs)


def test_reservoir_edges():
    rng = random.Random(0)
    assert st.reservoir_sample("ab", 5, rng) == ["a", "b"]
    assert st.reservoir_sample([], 5, rng) == st.reservoir_sample("abc", 0, rng) == []
