import math
import random

import numpy as np
import pytest

import entropy_and_loss as el


@pytest.mark.parametrize("seed", range(10))
def test_softmax_and_loss(seed):
    rng = random.Random(seed)
    scores = [rng.uniform(-5, 5) for _ in range(6)]
    expected = np.exp(scores) / np.exp(scores).sum()
    assert el.softmax(scores) == pytest.approx(expected)
    assert el.softmax([s + 5_000 for s in scores]) == pytest.approx(expected)
    assert el.log_loss(scores, 2) == pytest.approx(-math.log(expected[2]))
    batch = [scores, [0, 0], [1e4, -1e4]]
    assert el.softmax_rows(batch) == [el.softmax(row) for row in batch]


def test_loss_extremes():
    assert el.log_loss([800, 0], 1) == 800
    assert el.log_loss([0] * 10, 3) == pytest.approx(math.log(10))
    with pytest.raises(ValueError):
        el.softmax([])
    with pytest.raises(OverflowError):
        math.exp(710)


@pytest.mark.parametrize("score", [-30, -1.5, 0, 2, 30])
def test_binary_loss_equals_two_class_loss(score):
    assert el.binary_log_loss(score, 1) == pytest.approx(el.log_loss([0, score], 1), abs=1e-12)
    assert el.binary_log_loss(score, 0) == pytest.approx(el.log_loss([0, score], 0), abs=1e-12)


def test_entropy():
    assert el.entropy([]) == 0
    assert el.entropy("aaaa") == 0
    assert el.entropy("abcd") == 2
    assert el.entropy("aabb") == 1


def test_information_gain():
    labels = [0, 1, 1, 0]
    assert el.information_gain(labels, labels) == 1
    assert el.information_gain(labels, "xxxx") == 0
    assert el.information_gain(labels, "xyzw") == 1
    # the label says whether two switches differ: each one alone tells nothing
    assert el.information_gain(labels, [0, 0, 1, 1]) == el.information_gain(labels, [0, 1, 0, 1]) == 0
    with pytest.raises(ValueError):
        el.information_gain([], [])


def test_best_threshold():
    assert el.best_threshold([5, 1, 2, 9], [1, 0, 0, 1]) == (1, 3.5)
    with pytest.raises(ValueError):
        el.best_threshold([3, 3], [0, 1])


@pytest.mark.parametrize("target", [-1, 2])
def test_loss_rejects_unknown_class(target):
    with pytest.raises(ValueError):
        el.log_loss([1, 2], target)
