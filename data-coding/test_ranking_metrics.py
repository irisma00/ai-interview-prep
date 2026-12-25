import random
from itertools import permutations

import numpy as np
import pytest

import ranking_metrics as rm


@pytest.mark.parametrize("seed", range(20))
def test_both_auc_versions_agree_with_ties(seed):
    rng = random.Random(seed)
    actual = [0, 1] + [rng.randint(0, 1) for _ in range(28)]
    scores = [rng.randint(1, 8) / 8 for _ in actual]
    value = rm.auc(actual, scores)
    assert rm.auc_by_rank(actual, scores) == pytest.approx(value)
    assert rm.auc(actual, np.log(scores).tolist()) == value
    assert rm.auc(actual, [-s for s in scores]) == pytest.approx(1 - value)


@pytest.mark.parametrize("solve", [rm.auc, rm.auc_by_rank])
def test_auc_edges(solve):
    assert solve([0, 0, 1], [0.1, 0.2, 0.3]) == 1.0
    assert solve([0, 1, 0, 1], [0.5] * 4) == 0.5
    with pytest.raises(ValueError):
        solve([1, 1], [0.2, 0.3])


@pytest.mark.parametrize("solve", [rm.auc, rm.auc_by_rank])
@pytest.mark.parametrize("actual, scores", [([1, 0, 1], [0.9, 0.2]), ([1, 0], [0.9, 0.2, 0.4]), ([], [0.1])])
def test_auc_rejects_different_lengths(solve, actual, scores):
    with pytest.raises(ValueError, match="same length"):
        solve(actual, scores)


def test_first_k_results():
    ranked, relevant = list("xaybz"), {"a", "b", "c"}
    assert [rm.precision_at_k(ranked, relevant, k) for k in (1, 2, 4)] == [0, 0.5, 0.5]
    assert rm.recall_at_k(ranked, relevant, 4) == pytest.approx(2 / 3)
    assert rm.precision_at_k(["a"], relevant, 4) == 0.25
    assert rm.reciprocal_rank(ranked, relevant) == 0.5
    assert rm.reciprocal_rank(ranked, {"q"}) == rm.reciprocal_rank([], relevant) == 0
    with pytest.raises(ValueError):
        rm.precision_at_k(ranked, relevant, 0)
    with pytest.raises(ValueError):
        rm.recall_at_k(ranked, set(), 2)


def test_ndcg():
    grade_of = {"a": 3, "b": 0, "c": 2, "d": 1, "e": 2}
    scores = {order: rm.ndcg(order, grade_of, 3) for order in permutations(grade_of)}
    assert max(scores.values()) == pytest.approx(1)
    assert all(0 <= score <= 1 + 1e-12 for score in scores.values())
    assert scores["a", "c", "e", "d", "b"] == pytest.approx(1)
    assert rm.ndcg(["new", "a"], {"a": 1}, 2) == pytest.approx(1 / np.log2(3))
    assert rm.ndcg(["a"], {"a": 0}, 5) == rm.ndcg([], grade_of, 5) == 0
    # sorting only the returned grades hides the missing document
    assert round(rm.dcg([3, 0, 2, 1]) / rm.dcg([3, 2, 1, 0]), 2) == 0.93
    with pytest.raises(ValueError):
        rm.ndcg(["a"], grade_of, 0)


def test_repeats_and_bad_k_raise():
    with pytest.raises(ValueError):
        rm.ndcg(["a", "a"], {"a": 3, "b": 1}, 2)
    for k in (0, -1):
        with pytest.raises(ValueError):
            rm.recall_at_k(["a", "b"], {"a"}, k)
