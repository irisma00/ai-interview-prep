"""Scores for ranked lists."""
import math
from bisect import bisect_left, bisect_right


def precision_at_k(ranked, relevant, k):
    if k < 1:
        raise ValueError("k must be at least 1")
    return sum(item in relevant for item in ranked[:k]) / k


def recall_at_k(ranked, relevant, k):
    if k < 1:
        raise ValueError("k must be at least 1")
    if not relevant:
        raise ValueError("no relevant items, so recall is undefined")
    return sum(item in relevant for item in ranked[:k]) / len(relevant)


def reciprocal_rank(ranked, relevant):
    """1 / position of the first relevant item, 0 if there is none."""
    for place, item in enumerate(ranked, start=1):
        if item in relevant:
            return 1 / place
    return 0.0


def dcg(grades):
    return sum(grade / math.log2(place + 1)
               for place, grade in enumerate(grades, start=1))


def ndcg(ranked, grade_of, k):
    """grade_of maps each judged item to its grade."""
    if k < 1:
        raise ValueError("k must be at least 1")
    top = ranked[:k]
    if len(set(top)) < len(top):
        raise ValueError("an item is ranked twice")
    found = [grade_of.get(item, 0) for item in top]
    best = sorted(grade_of.values(), reverse=True)[:k]
    return dcg(found) / dcg(best) if any(best) else 0.0


def scores_by_label(actual, scores):
    if len(actual) != len(scores):
        raise ValueError("actual and scores must have the same length")
    positives = [s for label, s in zip(actual, scores) if label == 1]
    negatives = [s for label, s in zip(actual, scores) if label != 1]
    if not positives or not negatives:
        raise ValueError("AUC needs both classes")
    return positives, negatives


def auc(actual, scores):
    positives, negatives = scores_by_label(actual, scores)
    points = sum((p > n) + 0.5 * (p == n)
                 for p in positives for n in negatives)
    return points / (len(positives) * len(negatives))


def auc_by_rank(actual, scores):
    positives, negatives = scores_by_label(actual, scores)
    negatives.sort()
    points = 0.0
    for p in positives:
        below, up_to = bisect_left(negatives, p), bisect_right(negatives, p)
        # a tie adds 1 to up_to only: half a point
        points += (below + up_to) / 2
    return points / (len(positives) * len(negatives))
