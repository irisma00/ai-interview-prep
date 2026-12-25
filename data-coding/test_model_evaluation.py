import math
import random
import statistics

import numpy as np
import pytest

import model_evaluation as me


def test_split_keeps_pairs_and_rows():
    features = [f"row-{i}" for i in range(40)]
    labels = list(range(40))
    train, test = me.train_test_split(features, labels)
    assert (len(train), len(test)) == (30, 10)
    assert sorted(label for _, label in train + test) == labels
    assert all(feature == f"row-{label}" for feature, label in train + test)
    assert me.train_test_split(features, labels) == (train, test)
    assert me.train_test_split(features, labels, seed=1) != (train, test)


def test_split_edges():
    assert me.train_test_split([1], [1]) == ([(1, 1)], [])
    with pytest.raises(ValueError):
        me.train_test_split([1, 2], [1])


@pytest.mark.parametrize("seed", [None, 3])
@pytest.mark.parametrize("n, k", [(6, 3), (8, 3), (10, 4), (5, 5)])
def test_k_fold(n, k, seed):
    folds = me.k_fold(n, k, seed)
    sizes = [len(held_out) for _, held_out in folds]
    assert len(folds) == k and max(sizes) - min(sizes) <= 1
    assert sorted(row for _, held_out in folds for row in held_out) == list(range(n))
    for train, held_out in folds:
        assert sorted(train + held_out) == list(range(n))


@pytest.mark.parametrize("n, k", [(3, 4), (3, 1), (0, 0)])
def test_k_fold_invalid(n, k):
    with pytest.raises(ValueError):
        me.k_fold(n, k)


def test_precision_recall_f1():
    assert me.precision_recall_f1([1, 1, 0], [0, 0, 0]) == (0, 0, 0)
    assert me.precision_recall_f1([0, 0], [1, 0]) == (0, 0, 0)
    # flag everything with 2% positives: the example in the follow-ups
    precision, recall, f1 = me.precision_recall_f1([1] * 2 + [0] * 98, [1] * 100)
    assert (precision, recall, round(f1, 2)) == (0.02, 1, 0.04)
    assert f1 == pytest.approx(statistics.harmonic_mean([precision, recall]))
    with pytest.raises(ValueError):
        me.precision_recall_f1([1, 0], [1])


def test_confusion_table_agrees_with_binary_scores():
    rng = random.Random(5)
    actual = [rng.randint(0, 1) for _ in range(50)]
    predicted = [rng.randint(0, 1) for _ in range(50)]
    table = me.confusion_table(actual, predicted)
    assert me.class_scores(table)[1] == pytest.approx(me.precision_recall_f1(actual, predicted))
    recalls = {c: recall for c, (_, recall, _) in me.class_scores(table).items()}
    assert me.accuracy_by_class_fixed(actual, predicted) == pytest.approx(recalls)
    assert me.table_accuracy(table) == sum(a == p for a, p in zip(actual, predicted)) / 50


def test_confusion_table_edges():
    table = me.confusion_table(["a", "a"], ["a", "b"])
    assert table == {"a": {"a": 1, "b": 1}, "b": {"a": 0, "b": 0}}
    assert me.macro_f1(me.class_scores(table)) == pytest.approx(1 / 3)
    assert me.table_accuracy(me.confusion_table([], [])) == 0
    with pytest.raises(ValueError):
        me.confusion_table(["a"], [])


def test_regression_errors_match_numpy():
    actual, predicted = np.array([1.5, -2, 8, 4]), np.array([1, 0, 7.5, 9])
    errors = me.regression_errors(actual.tolist(), predicted.tolist())
    assert errors["mae"] == pytest.approx(np.mean(np.abs(actual - predicted)))
    assert errors["mse"] == pytest.approx(np.mean((actual - predicted) ** 2))
    assert errors["rmse"] == pytest.approx(np.sqrt(np.mean((actual - predicted) ** 2)))
    assert errors["rmse"] >= errors["mae"]


def test_regression_error_properties():
    assert me.regression_errors([2, 9], [2, 9])["rmse"] == 0
    assert me.regression_errors([0, 10, 20], [5, 5, 25])["rmse"] == 5
    for args in (([], []), ([1], [1, 2])):
        with pytest.raises(ValueError):
            me.regression_errors(*args)


def test_accuracy_by_class_fixed():
    actual = ["ripe"] * 4 + ["green"] * 3 + ["rotten"]
    predicted = ["ripe"] * 6 + ["green", "ripe"]
    shares = me.accuracy_by_class_fixed(actual, predicted)
    assert sum(shares[c] * actual.count(c) for c in shares) == pytest.approx(5)
    assert round(sum(shares.values()) / 3, 2) == 0.44
    with pytest.raises(ValueError):
        me.accuracy_by_class_fixed(["a"], [])


@pytest.mark.parametrize("seed", range(5))
def test_stratified_split(seed):
    labels = ["a"] * 40 + ["b"] * 12 + ["c"]
    train, test = me.stratified_split(labels, seed=seed)
    assert sorted(train + test) == list(range(53))
    assert [sum(labels[row] == c for row in test) for c in "abc"] == [10, 3, 0]
    assert me.stratified_split(labels, seed=seed) == (train, test)


def test_random_split_can_miss_all_positives():
    assert round(math.comb(76, 20) / math.comb(80, 20), 2) == 0.31


def test_calibration():
    assert me.calibration_error([1, 0], [1.0, 0.0]) == 0
    assert me.calibration_error([0, 0], [1.0, 1.0]) == 1
    # drawing labels from the predicted chances gives a small error
    rng = random.Random(7)
    chances = [rng.random() for _ in range(20_000)]
    labels = [int(rng.random() < c) for c in chances]
    assert me.calibration_error(labels, chances, bins=10) < 0.02
    assert me.calibration_error(labels, [c ** 3 for c in chances], bins=10) > 0.1
    assert sum(size for size, _, _ in me.calibration_table(labels, chances)) == 20_000
    with pytest.raises(ValueError):
        me.calibration_error([1], [0.5, 0.5])


def test_two_or_fewer_of_four_rainy_days():
    assert round(sum(math.comb(4, k) * 0.9 ** k * 0.1 ** (4 - k) for k in range(3)), 2) == 0.05


@pytest.mark.parametrize("labels, chances", [([], []), ([1], [1.5]), ([1], [-0.3]), ([1], [float("nan")])])
def test_calibration_rejects_bad_input(labels, chances):
    with pytest.raises(ValueError):
        me.calibration_error(labels, chances)


def test_stratified_split_edges():
    assert me.stratified_split([0, 0, 1, 1])[1] == []
    for share in (0, 1, -0.5, 1.5):
        with pytest.raises(ValueError):
            me.stratified_split([0, 1], share)
