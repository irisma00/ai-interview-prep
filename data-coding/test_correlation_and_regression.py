import random

import numpy as np
import pytest

import correlation_and_regression as cr


def noisy_points(seed):
    rng = random.Random(seed)
    xs = [rng.uniform(-3, 3) for _ in range(20)]
    return xs, [4 - 0.7 * x + rng.gauss(0, 1) for x in xs]


@pytest.mark.parametrize("seed", range(5))
def test_lines_match_numpy(seed):
    xs, ys = noisy_points(seed)
    expected = tuple(np.polyfit(xs, ys, 1))
    assert cr.fit_line(xs, ys) == pytest.approx(expected)
    assert cr.fit_line_from_sums(zip(xs, ys)) == pytest.approx(expected)
    assert cr.descend_line(xs, ys) == pytest.approx(expected, abs=1e-6)


@pytest.mark.parametrize("seed", range(5))
def test_correlation_and_r_squared(seed):
    xs, ys = noisy_points(seed)
    r = cr.pearson(xs, ys)
    slope, intercept = cr.fit_line(xs, ys)
    assert r == pytest.approx(np.corrcoef(xs, ys)[0, 1])
    assert cr.r_squared(ys, [slope * x + intercept for x in xs]) == pytest.approx(r * r)
    assert cr.pearson([60 * x + 5 for x in xs], ys) == pytest.approx(r)


def test_r_squared_reference_points():
    actual = [1, 2, 6]
    assert cr.r_squared(actual, actual) == 1
    assert cr.r_squared(actual, [3, 3, 3]) == pytest.approx(0)
    assert cr.r_squared(actual, [6, 2, 1]) < 0


@pytest.mark.parametrize("value", [3, 0.1])
def test_constant_lists_raise(value):
    flat, other = [value] * 3, [1, 2, 4]
    for call in (cr.fit_line, cr.pearson, cr.r_squared):
        with pytest.raises(ValueError):
            call(flat, other)
    with pytest.raises(ValueError):
        cr.pearson(other, flat)


def test_different_lengths_raise():
    for call in (cr.fit_line, cr.pearson, cr.cosine, cr.r_squared):
        with pytest.raises(ValueError):
            call([1, 2, 3], [1, 2])


def test_empty_lists_raise():
    for call in (cr.fit_line, cr.pearson, cr.r_squared):
        with pytest.raises(ValueError):
            call([], [])


def test_running_sums():
    ys = [9, 8, 6, 6, 1]
    # float timestamps lose the digits that matter, whole numbers do not
    for solve_ok in (cr.fit_line([1.7e9 + i for i in range(5)], ys),
                     cr.fit_line_from_sums((1_700_000_000 + i, y) for i, y in enumerate(ys))):
        assert solve_ok[0] == pytest.approx(-1.8)
    assert abs(cr.fit_line_from_sums((1.7e9 + i, y) for i, y in enumerate(ys))[0] + 1.8) > 1
    for points in ([], [(2, 1)], [(2, 1), (2, 5)]):
        with pytest.raises(ValueError):
            cr.fit_line_from_sums(points)


@pytest.mark.parametrize("seed", range(10))
def test_spearman(seed):
    rng = random.Random(seed)
    xs, ys = [[rng.randint(0, 9) for _ in range(12)] for _ in range(2)]
    # average rank = values below + half of the other equal ones + 1
    assert cr.ranks(xs) == [sum(v < x for v in xs) + (xs.count(x) + 1) / 2 for x in xs]
    assert cr.spearman(xs, ys) == pytest.approx(cr.pearson(cr.ranks(xs), cr.ranks(ys)))
    assert cr.spearman([x ** 3 for x in xs], ys) == pytest.approx(cr.spearman(xs, ys))


def test_spearman_edges():
    assert cr.ranks([]) == []
    assert round(cr.spearman([1, 2, 3, 4, 5, 6], [2, 3, 5, 9, 40, 30]), 2) == 0.94
    assert cr.spearman([1, 2, 3], [9, 5, 1]) == pytest.approx(-1)
    with pytest.raises(ValueError):
        cr.spearman([1, 2], [3, 3])


def test_cosine():
    assert cr.cosine([1, 2], [-2, -4]) == pytest.approx(-1)
    assert cr.cosine([0, 0], [1, 2]) == 0.0
    u, v = [0.6, 0.8], [1.0, 0.0]           # length 1: squared distance is 2 - 2 * cosine
    assert sum((a - b) ** 2 for a, b in zip(u, v)) == pytest.approx(2 - 2 * cr.cosine(u, v))


def test_nan_has_no_rank():
    with pytest.raises(ValueError):
        cr.ranks([1.0, float("nan"), 2.0])


@pytest.mark.parametrize("x", [0.7, 0.1, 1.7e9 + 0.3])
def test_running_sums_reject_equal_float_x(x):
    with pytest.raises(ValueError):
        cr.fit_line_from_sums((x, y) for y in range(7))
