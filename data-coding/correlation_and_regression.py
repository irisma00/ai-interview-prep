"""Similarity of two lists, and straight-line fits."""
import math


def dot(u, v):
    if len(u) != len(v):
        raise ValueError("the lists must have the same length")
    return sum(a * b for a, b in zip(u, v))


def cosine(u, v):
    size = math.hypot(*u) * math.hypot(*v)
    product = dot(u, v)
    return product / size if size else 0.0


def deviations(values):
    center = sum(values) / len(values)
    return [v - center for v in values]


def pearson(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("the lists must have the same length")
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        raise ValueError("each list needs at least two different values")
    return cosine(deviations(xs), deviations(ys))


def ranks(values):
    """Rank 1 is the smallest. Equal values get their average rank."""
    if any(value != value for value in values):
        raise ValueError("nan has no rank")
    order = sorted(range(len(values)), key=lambda row: values[row])
    result = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        for row in order[start:end]:
            result[row] = (start + 1 + end) / 2
        start = end
    return result


def spearman(xs, ys):
    return pearson(ranks(xs), ranks(ys))


def fit_line(xs, ys):
    if len(xs) != len(ys) or len(set(xs)) < 2:
        raise ValueError("need equal lengths and two different x values")
    dx = deviations(xs)
    slope = dot(dx, ys) / dot(dx, dx)
    return slope, (sum(ys) - slope * sum(xs)) / len(xs)


def descend_line(xs, ys, rate=0.05, steps=1000):
    slope = intercept = 0.0
    for _ in range(steps):
        push_slope = push_intercept = 0.0
        for x, y in zip(xs, ys):
            miss = y - (slope * x + intercept)
            push_slope += miss * x
            push_intercept += miss
        slope += rate * 2 * push_slope / len(xs)
        intercept += rate * 2 * push_intercept / len(xs)
    return slope, intercept


def r_squared(actual, predicted):
    if len(actual) != len(predicted) or len(set(actual)) < 2:
        raise ValueError("need equal lengths and two different actual values")
    misses = [a - p for a, p in zip(actual, predicted)]
    spread = deviations(actual)
    return 1 - dot(misses, misses) / dot(spread, spread)


def fit_line_from_sums(points):
    n = x_sum = y_sum = xx_sum = xy_sum = 0
    low, high = math.inf, -math.inf
    for x, y in points:
        n += 1
        x_sum += x
        y_sum += y
        xx_sum += x * x
        xy_sum += x * y
        low, high = min(low, x), max(high, x)
    spread = n * xx_sum - x_sum * x_sum
    if low >= high or spread == 0:
        raise ValueError("need at least two different x values")
    slope = (n * xy_sum - x_sum * y_sum) / spread
    return slope, (y_sum - slope * x_sum) / n
