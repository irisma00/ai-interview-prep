"""Summaries that are updated one value at a time."""
import heapq


class StreamMedian:
    def __init__(self):
        # smaller half, negated so that the largest is on top
        self.lower = []
        # larger half, holds the extra value of an odd count
        self.upper = []

    def add(self, value):
        if self.lower and value < -self.lower[0]:
            heapq.heappush(self.lower, -value)
        else:
            heapq.heappush(self.upper, value)
        if len(self.lower) > len(self.upper):
            heapq.heappush(self.upper, -heapq.heappop(self.lower))
        elif len(self.upper) > len(self.lower) + 1:
            heapq.heappush(self.lower, -heapq.heappop(self.upper))

    def current(self):
        if not self.upper:
            raise ValueError("no values")
        if len(self.upper) > len(self.lower):
            return self.upper[0]
        return (self.upper[0] - self.lower[0]) / 2      # lower is negated


class RunningStats:
    def __init__(self, count=0, mean=0.0, squares=0.0):
        self.count = count
        self.mean = mean
        self.squares = squares      # sum of squared gaps from the mean

    def add(self, value):
        gap = value - self.mean
        self.count += 1
        self.mean += gap / self.count
        self.squares += gap * (value - self.mean)

    def variance(self, ddof=1):
        if self.count <= ddof:
            raise ValueError("too few values")
        return self.squares / (self.count - ddof)

    def merge(self, other):
        count = self.count + other.count
        if count == 0:
            return RunningStats()
        gap = other.mean - self.mean
        mean = self.mean + gap * other.count / count
        between = gap * gap * self.count * other.count / count
        squares = self.squares + other.squares + between
        return RunningStats(count, mean, squares)


def smooth(values, weight):
    if not 0 < weight <= 1:
        raise ValueError("weight must be above 0 and at most 1")
    result = []
    for value in values:
        level = result[-1] if result else value
        result.append(level + weight * (value - level))
    return result


def smooth_from_zero(values, weight):
    if not 0 < weight <= 1:
        raise ValueError("weight must be above 0 and at most 1")
    level, missing, result = 0.0, 1.0, []
    for value in values:
        level += weight * (value - level)
        missing *= 1 - weight           # weight still on the start value 0
        result.append(level / (1 - missing))
    return result


def reservoir_sample(stream, k, rng):
    kept = []
    for seen, item in enumerate(stream, start=1):
        if seen <= k:
            kept.append(item)
        else:
            spot = rng.randrange(seen)
            if spot < k:
                kept[spot] = item
    return kept
