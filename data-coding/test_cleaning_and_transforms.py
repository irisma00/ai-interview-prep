import math
import random
import statistics

import numpy as np
import pytest

import cleaning_and_transforms as ct


def test_standardize_matches_numpy():
    train = [3.5, -2, 8, 8, 0.25]
    fitted = ct.fit_standardizer(train)
    assert ct.standardize(train, *fitted) == pytest.approx((np.array(train) - np.mean(train)) / np.std(train))
    assert ct.standardize([100], *fitted) == pytest.approx([(100 - np.mean(train)) / np.std(train)])
    with pytest.raises(ValueError):
        ct.fit_standardizer([])


def test_constant_lists():
    for n in range(1, 40):
        flat = [0.1] * n
        assert ct.standardize(flat, *ct.fit_standardizer(flat)) == [0.0] * n
        assert ct.rescale(flat) == [0.0] * n


def test_rescale():
    assert ct.rescale([5, -5, 0]) == [1.0, 0.0, 0.5]
    assert ct.rescale([1, 2, 5], 10, 18) == [10, 12, 18]
    assert ct.rescale([]) == []


def test_robust_scale():
    usual = [40, 45, 50, 55, 60, 70]
    small, huge = ct.robust_scale(usual + [400]), ct.robust_scale(usual + [4_000_000])
    assert small[:-1] == huge[:-1]          # the size of the outlier does not matter
    with pytest.raises(ValueError):
        ct.robust_scale([1, 1, 1, 1, 9])


def test_outliers():
    assert ct.split_outliers([31, 29, 35, 33, 30, 34, 240, -90]) == ([31, 29, 35, 33, 30, 34], [240, -90])
    assert ct.split_outliers([7, 7, 7, 7, 8]) == ([7, 7, 7, 7], [8])
    with pytest.raises(ValueError):
        ct.split_outliers([])


def test_iqr_rule_flags_about_0_7_percent_of_normal_data():
    share = 2 * statistics.NormalDist().cdf(4 * statistics.NormalDist().inv_cdf(0.25))
    assert round(share, 3) == 0.007


def test_largest_possible_z_score():
    for n in range(2, 20):
        values = [0] * (n - 1) + [1]
        assert max(ct.standardize(values, *ct.fit_standardizer(values))) == pytest.approx(math.sqrt(n - 1))


def test_fill_gaps():
    column = [None, 2, 8, 0, None]
    assert ct.fill_gaps(column) == ([2, 2, 8, 0, 2], [True, False, False, False, True])
    assert column == [None, 2, 8, 0, None]
    assert ct.fill_gaps([None, None]) == ([None, None], [True, True])
    assert ct.fill_gaps([]) == ([], [])


@pytest.mark.parametrize("width", [1, 2, 5, 12])
def test_moving_average_matches_numpy(width):
    rng = random.Random(width)
    values = [rng.uniform(-5, 5) for _ in range(12)]
    expected = np.convolve(values, np.ones(width) / width, mode="valid")
    assert ct.moving_average(values, width) == pytest.approx(expected)


def test_moving_average_edges():
    assert ct.moving_average([1, 2], 3) == []
    with pytest.raises(ValueError):
        ct.moving_average([1, 2], 0)


def test_one_hot():
    train = ["b", "a", "c", "a"]
    categories = ct.fit_categories(train)
    rows = ct.one_hot(train, categories)
    assert [categories[row.index(1)] for row in rows] == train
    assert all(sum(row) == 1 for row in rows)
    assert ct.one_hot(["z"], categories) == [[0, 0, 0]]
    assert ct.one_hot([], categories) == []


def test_past_average_does_not_leak():
    sales = [5, 9, 1, 7, 3, 8]
    before = ct.past_average_fixed(sales, 3)
    for day in range(len(sales)):
        changed = sales[:]
        changed[day] += 100
        after = ct.past_average_fixed(changed, 3)
        assert after[:day + 1] == before[:day + 1]
        assert after[day + 1:day + 4] != before[day + 1:day + 4] or day == len(sales) - 1
    # full windows equal the moving average that ends one day earlier
    assert before[3:] == pytest.approx(ct.moving_average(sales, 3)[:-1])
    with pytest.raises(ValueError):
        ct.past_average_fixed(sales, 0)
