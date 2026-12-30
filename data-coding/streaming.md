# Streams

Values arrive one by one, and only a small summary fits in memory. Code: [`streaming.py`](streaming.py).

## How do you keep the middle value up to date while numbers arrive?
<!-- id: dc-running-median | related: dc-median, dc-running-variance, lc-4 -->

**Task:** Build an object with `add(value)` and `current()`. The second method returns the median of everything added so far.

```python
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
```

```pycon
>>> readings = StreamMedian()
>>> for value in [14, 3, 20, 9, 1]:
...     readings.add(value)
...     print(value, readings.current())
14 14
3 8.5
20 14
9 11.5
1 9
```

**How it works:** Only the values around the center matter, so keep the data in two heaps that meet there. The top of `lower` is the largest small value, and the top of `upper` is the smallest large value. A new value goes to the side where it belongs. If the sides then differ by too much, one top crosses over. With an odd count, `upper` has the extra value and its top is the median. `add` costs O(log n) and `current` costs O(1).

**Edge cases:**
- `current()` before the first `add`: raise an error.
- Python's `heapq` puts the smallest item on top. `lower` needs the largest, so it stores each value with a changed sign. Forgetting to change it back is the usual mistake.
- Repeated values can be in both heaps. That is fine.

**Follow-ups:**
- *What is the simplest correct answer?* A sorted list with `bisect.insort`. Each insert moves up to n items, which is quick enough for a few thousand values.
- *And the median of the last hour only?* Values must then also leave. Keep the window in a sorted structure, or mark expired heap items and drop them when they come to the top.
- *What if n values do not fit in memory?* Accept an approximation: a histogram with fixed bins, or a quantile sketch such as t-digest.

**Mock interview:**

**Interviewer:** Response times arrive one by one. After each one I want the median so far.

**Candidate:** Do you keep all of them, or only a recent window?

**Interviewer:** All of them.

**Candidate:** The simple version is a sorted list with insertion, O(n) per value. To be faster I use two heaps: small values on one side, large values on the other. The median is at the border between them.

**Interviewer:** Show me the state after 14, 3 and 20.

**Candidate:** 14 goes into `upper`. Then 3 also goes there, because `lower` is still empty. Now `upper` has two more values than `lower`, so its smallest, 3, moves over. The median is halfway between 3 and 14: 8.5. Then 20 goes into `upper`, which has 14 and 20. With three values, the top of `upper` is the median: 14.

**Interviewer:** Which facts must stay true after each call?

**Candidate:** Two. No value in `lower` is larger than a value in `upper`. And `upper` has the same size as `lower` or exactly one more. If both hold, `current` is right.

**Interviewer:** How would you test it?

**Candidate:** I feed random lists with repeats, and after each value I compare with the median of the sorted prefix.

## How do you track mean and variance while values stream in?
<!-- id: dc-running-variance | related: dc-variance, dc-mean, dc-running-median, stat-standard-error -->

**Task:** Build an object that takes one value at a time and can report mean and variance at any moment, without storing the values. Two such objects can be merged.

```python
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
```

```pycon
>>> stats = RunningStats()
>>> for value in [12, 15, 11, 18]:
...     stats.add(value)
>>> round(stats.mean, 6), round(stats.variance(), 6)
(14.0, 10.0)
```

**How it works:** This is Welford's method. `gap` is the distance from the new value to the old mean. The mean moves toward the value by `gap / count`. The sum of squared gaps then grows by the old gap times the new gap. Each step is O(1) in time and memory.

**Edge cases:**
- Both factors matter. `gap * gap` adds too much, and the squared new gap adds too little.
- The shortcut "mean of the squares minus square of the mean" also needs one pass, but it fails for large values with a small spread. The variance here is 7.5, and the shortcut finds none:

```pycon
>>> large = [1e9 + v for v in [12, 15, 11, 18]]
>>> sum(v * v for v in large) / 4 - (sum(large) / 4) ** 2
0.0
```

- An empty object has no mean. Here `mean` stays 0.0, so check `count` before you show it.

**Follow-ups:**
- *Why does `merge` need the term `between`?* Each part measured its gaps from its own mean. If the two means differ, the values are more spread out together than apart.
- *How do you remove an old value?* Run the update backwards. Rounding errors stay behind, so rebuild the numbers from time to time.
- *Which layer in a neural network keeps such numbers?* Batch normalization. It uses an exponential average, since the activations change during training.

**Mock interview:**

**Interviewer:** A sensor sends a value each second. I want the standard deviation so far, at any time.

**Candidate:** I cannot keep all values, so I keep three numbers: the count, the mean and the sum of squared gaps from the mean.

**Interviewer:** The mean moves with each value. Then all your old gaps are wrong.

**Candidate:** The update accounts for that. I take the gap to the old mean, move the mean, and add the old gap times the new gap.

**Interviewer:** Show it with 12, 15, 11, 18.

**Candidate:** After 12 the mean is 12 and the sum is 0. For 15 the gap is 3, the mean becomes 13.5, and I add 3 times 1.5, so 4.5. For 11 the gap is -2.5, the mean becomes 12.667, and I add 4.167. For 18 the gap is 5.333, the mean becomes 14, and I add 21.333. The sum is 30, so the variance is 30 / 3 = 10, and the standard deviation is its root, about 3.16.

**Interviewer:** Check that.

**Candidate:** The gaps from 14 are -2, 1, -3 and 4. The squares are 4, 1, 9 and 16, together 30.

**Interviewer:** Now there are 50 sensors on 50 machines, and I want one number for all.

**Candidate:** Each machine sends its three numbers. I merge them in pairs: add the counts, take the weighted mean, and add the two sums plus a term for the distance between the means. The order of merging does not matter, apart from rounding.

## How do you smooth a series so that recent values count more?
<!-- id: dc-exponential-average | related: dc-moving-average, dc-mean, stat-forecast-baseline -->

**Task:** Write the exponential moving average. `weight` is the share of the newest value.

```python
def smooth(values, weight):
    if not 0 < weight <= 1:
        raise ValueError("weight must be above 0 and at most 1")
    result = []
    for value in values:
        level = result[-1] if result else value
        result.append(level + weight * (value - level))
    return result
```

```pycon
>>> smooth([20, 24, 16, 30], 0.25)
[20.0, 21.0, 19.75, 22.3125]
```

**How it works:** The level moves a fixed share of the way toward each new value. A value that is s steps old has the weight `weight * (1 - weight)^s`, so its influence fades but never ends. Unlike a moving window, this needs one stored number for any amount of smoothing. O(n) time.

**Edge cases:**
- The first value has no level before it. Starting at the first value is simple, but that value then keeps a large influence for a while.
- Starting at 0 pulls the early results toward 0. Dividing by the total weight given so far repairs this:

```python
def smooth_from_zero(values, weight):
    if not 0 < weight <= 1:
        raise ValueError("weight must be above 0 and at most 1")
    level, missing, result = 0.0, 1.0, []
    for value in values:
        level += weight * (value - level)
        missing *= 1 - weight           # weight still on the start value 0
        result.append(level / (1 - missing))
    return result
```

```pycon
>>> [round(v, 2) for v in smooth_from_zero([20, 24, 16, 30], 0.25)]
[20.0, 22.29, 19.57, 23.38]
```

- One `nan` in the input makes every later result `nan`. Skip gaps before the update.

**Follow-ups:**
- *After how many steps has a value lost half of its influence?* After log(0.5) / log(1 - weight) steps. For 0.25 that is about 2.4 steps.
- *The readings come at uneven times. What changes?* The weight depends on the gap: `1 - exp(-gap / tau)`, where `tau` sets how fast the past fades. A long pause then gives the new value more weight.
- *Where is this used in training?* Momentum and Adam average gradients this way. Adam starts at 0 and applies the correction above.

**Mock interview:**

**Interviewer:** Our dashboard shows a jumpy latency number. Smooth it.

**Candidate:** Does the smoothed line have to react within a known time, for example a minute?

**Interviewer:** It should show a real change after a few readings.

**Candidate:** Then I use an exponential moving average. The new level is the old level plus a share of the distance to the new value. With a share of 0.25, about 76% of a lasting jump is visible after five readings.

**Interviewer:** How did you get 76%?

**Candidate:** Each reading closes a quarter of the remaining distance. After five, 0.75 to the fifth power is left, about 0.24.

**Interviewer:** Why not the average of the last ten readings?

**Candidate:** That works too, but it stores ten numbers per series, and an outlier causes two jumps: one when it enters and one when it leaves. Here it causes one jump that fades.

**Interviewer:** Can you use the smoothed value for an alert?

**Candidate:** For a slow drift, yes. For a sudden failure it reacts late, so I would keep a second rule on the raw value. And I would not smooth percentiles that are already computed per minute, because an average of percentiles is not a percentile of the whole.

## How do you pick k random items from a stream of unknown length?
<!-- id: dc-reservoir-sampling | related: dc-weighted-sampling, dc-shuffle, stat-selection-bias -->

**Task:** Read a stream once and return k items, so that each item has the same chance to be chosen. Only k items may be in memory.

```python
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
```

```pycon
>>> import random
>>> reservoir_sample(range(1, 1001), 4, random.Random(2))
[152, 753, 297, 13]
```

**How it works:** Keep the first k items. After that, item number `seen` enters with probability k / seen and replaces a random kept item. Say an item is in the sample. At step s it is thrown out with probability (k / s) * (1 / k) = 1 / s, so it stays with probability (s - 1) / s. Over all later steps these factors cancel, and k / n is left for every item. O(n) time, O(k) memory.

A count over many runs confirms it. Two of five letters means 0.4 for each:

```pycon
>>> from collections import Counter
>>> rng = random.Random(0)
>>> tally = Counter()
>>> for _ in range(20_000):
...     tally.update(reservoir_sample("abcde", 2, rng))
>>> [round(tally[letter] / 20_000, 2) for letter in "abcde"]
[0.4, 0.39, 0.41, 0.4, 0.4]
```

**Edge cases:**
- A stream with fewer than k items returns all of them. Check the length if the caller needs exactly k.
- `rng.randrange(seen)` must include the current item. With `seen - 1` as the limit, late items enter too often.
- The order of the result is not random: an early item that survives stays at its place. Shuffle the result if the order matters.

**Follow-ups:**
- *The stream is a file with a billion lines. Can you call the generator less often?* Yes. Draw how many lines to skip until the next replacement. This needs about k * log(n / k) replacements (Algorithm L).
- *Two machines each hold a sample of their own stream. How do you combine them?* Not by picking evenly from both. Fill each place from stream one with a probability that matches its share of the items not yet drawn.
- *How do you sample 1% rather than k items?* Keep each item with probability 0.01. To keep all events of a user together, hash the user id and keep 1 of 100 hash values.

**Mock interview:**

**Interviewer:** Log lines pass by. At the end I want 100 random ones.

**Candidate:** Do we know how many lines there will be?

**Interviewer:** No, and they do not fit in memory.

**Candidate:** Then I keep the first 100. Line number 101 gets in with probability 100/101 and pushes out a random kept line. Line s gets in with probability 100/s.

**Interviewer:** The early lines had an easier start. Is that fair?

**Candidate:** Yes, because they have to survive more rounds. Take two lines and k = 1. The first is kept, the second replaces it with probability 1/2. Both end with 1/2. A third enters with 1/3, and each earlier one is left with 1/2 times 2/3, also 1/3.

**Interviewer:** How would you test it?

**Candidate:** With a tiny stream and many runs. For 2 of 5 letters each letter should appear in about 40% of the runs. After 20,000 runs the standard error is about 0.0035, so 0.39 to 0.41 is fine. A letter at 0.45 would be a bug.

**Interviewer:** I also want errors to be chosen more often than normal lines.

**Candidate:** The simplest way is two reservoirs, one per type, each with its own size. I store how many lines of each type passed, so that any later estimate can be weighted back.
