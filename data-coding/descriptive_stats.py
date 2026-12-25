"""Center, spread, rank and histogram of a list."""
import math
import random
from collections import Counter


def median(values):
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    left, right = (len(ordered) - 1) // 2, len(ordered) // 2
    return (ordered[left] + ordered[right]) / 2


def kth_smallest(values, k):
    """Return the value at position k of the sorted list, counting from 0."""
    if not 0 <= k < len(values):
        raise ValueError("k is out of range")
    pool = list(values)
    while True:
        pivot = random.choice(pool)
        below = [v for v in pool if v < pivot]
        up_to_pivot = len(below) + pool.count(pivot)
        if k < len(below):
            pool = below
        elif k < up_to_pivot:
            return pivot
        else:
            pool = [v for v in pool if v > pivot]
            k -= up_to_pivot


def merge_sort(values):
    if len(values) < 2:
        return values[:]
    half = len(values) // 2
    left, right = merge_sort(values[:half]), merge_sort(values[half:])
    merged = []
    i = j = 0
    while len(merged) < len(values):
        if j == len(right) or (i < len(left) and left[i] <= right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged


def percentile(values, q):
    if not values or not 0 <= q <= 100:
        raise ValueError("need values, and q from 0 to 100")
    ordered = sorted(values)
    whole, part = divmod((len(ordered) - 1) * q / 100, 1)
    i = int(whole)
    if part == 0:
        return ordered[i]
    return ordered[i] * (1 - part) + ordered[i + 1] * part


def mean(values):
    count = len(values)
    if count == 0:
        raise ValueError("no values to average")
    return math.fsum(values) / count


def mean_of_stream(stream):
    count, average = 0, 0.0
    for value in stream:
        count += 1
        average += (value - average) / count
    if count == 0:
        raise ValueError("no values to average")
    return average


def variance(values, ddof=1):
    """Divide by n - ddof: ddof=1 for a sample, ddof=0 for a full
    population."""
    if len(values) <= ddof:
        raise ValueError("too few values")
    center = mean(values)
    return math.fsum((v - center) ** 2 for v in values) / (len(values) - ddof)


def std(values, ddof=1):
    return math.sqrt(variance(values, ddof))


def variance_with_loops(values, ddof=1):
    n = len(values)
    if n <= ddof:
        raise ValueError("too few values")
    center = squares = 0.0
    for value in values:
        center += value / n
    for value in values:
        squares += (value - center) ** 2
    return squares / (n - ddof)


def modes(values):
    tally = Counter(values)
    best = max(tally.values(), default=0)
    return [value for value, times in tally.items() if times == best]


def modes_one_loop(values):
    seen, best, winners = {}, 0, []
    for value in values:
        seen[value] = seen.get(value, 0) + 1
        if seen[value] > best:
            best, winners = seen[value], [value]
        elif seen[value] == best:
            winners.append(value)
    return winners


def histogram(values, bins):
    if not values or bins < 1:
        raise ValueError("need values and at least one bin")
    low, high = min(values), max(values)
    if low == high:
        raise ValueError("all values are equal, so the bins have no width")
    counts = [0] * bins
    for value in values:
        spot = int((value - low) * bins // (high - low))
        # the maximum is in the last bin
        counts[min(spot, bins - 1)] += 1
    edges = [low + (high - low) * i / bins for i in range(bins + 1)]
    return edges, counts
