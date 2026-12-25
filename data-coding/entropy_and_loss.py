"""Softmax, log loss, entropy and information gain."""
import math
from collections import Counter


def log_softmax(scores):
    top = max(scores)
    log_total = math.log(sum(math.exp(s - top) for s in scores))
    return [s - top - log_total for s in scores]


def softmax(scores):
    return [math.exp(v) for v in log_softmax(scores)]


def log_loss(scores, target):
    """Loss for one example. target is the position of the true class."""
    if not 0 <= target < len(scores):
        raise ValueError("target must be a position in scores")
    return -log_softmax(scores)[target]


def binary_log_loss(score, label):
    return max(score, 0) - score * label + math.log1p(math.exp(-abs(score)))


def entropy(labels):
    """Average surprise in bits: 0 if all labels are the same."""
    n = len(labels)
    return sum(c / n * math.log2(n / c) for c in Counter(labels).values())


def information_gain(labels, feature):
    if not labels or len(labels) != len(feature):
        raise ValueError("need one feature value per label")
    groups = {}
    for label, value in zip(labels, feature):
        groups.setdefault(value, []).append(label)
    after = sum(len(g) / len(labels) * entropy(g) for g in groups.values())
    return entropy(labels) - after


def best_threshold(numbers, labels):
    """Return (gain, threshold) of the best rule `number <= threshold`."""
    levels = sorted(set(numbers))
    if len(levels) < 2:
        raise ValueError("need at least two different numbers")
    middles = [(a + b) / 2 for a, b in zip(levels, levels[1:])]
    return max((information_gain(labels, [x <= m for x in numbers]), m)
               for m in middles)


def softmax_rows(rows):
    return [softmax(row) for row in rows]
