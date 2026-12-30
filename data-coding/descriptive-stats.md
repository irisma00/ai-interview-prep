# Descriptive statistics

Center, spread and rank of a list, and the counts behind a histogram. Functions that read a stream are in [`streaming.md`](streaming.md). Code: [`descriptive_stats.py`](descriptive_stats.py).

## How do you find the middle value of a list without a full sort?
<!-- id: dc-median | related: dc-running-median, dc-percentile, stat-mean-vs-median -->

**Task:** Write `median(values)` for numbers in any order. Leave the caller's list as it was.

```python
def median(values):
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    left, right = (len(ordered) - 1) // 2, len(ordered) // 2
    return (ordered[left] + ordered[right]) / 2
```

```pycon
>>> median([34, 8, 21])
21.0
>>> median([34, 8, 21, 60])
27.5
```

**How it works:** In sorted order, the two positions `(n - 1) // 2` and `n // 2` surround the center. For 3 values they are both 1, so the same number is averaged with itself. For 4 values they are 1 and 2. One formula covers both cases, and the result is always a float. The sort dominates the cost: O(n log n) time, plus O(n) memory for the sorted copy.

**Edge cases:**
- No values: there is no center, so raise a `ValueError`.
- `values.sort()` would reorder the list for everybody who holds it. `sorted` builds a new one.
- Labels such as "small, medium, large" can be sorted but not averaged. Return the left middle value for them.

**Follow-ups:**
- *Is there a method with linear time?* Quickselect. Split the values around a random pivot and keep only the side with the wanted position. Average time is O(n). A long run of bad pivots costs O(n^2), which is very rare.

```python
import random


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
```

```pycon
>>> kth_smallest([34, 8, 21, 60], 1)
21
```

- *How do you do it without `sorted`?* Write the sort yourself and leave the rest as it is. Merge sort costs O(n log n) for any input order. On a tie it takes from the left half, so equal items keep their order:

```python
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
```

```pycon
>>> merge_sort([9, 2, 7, 2, 5])
[2, 2, 5, 7, 9]
```

- *Which statistic do you report for house prices?* The median. One palace moves the mean by a lot and the median by one position at most.
- *Can you combine the medians of two files?* No. You need the values, or at least a histogram of each file.

**Mock interview:**

**Interviewer:** I need the median of some sensor readings.

**Candidate:** Are they in order? And with an even number of readings, should I average the middle pair?

**Interviewer:** Any order. Averaging is fine.

**Candidate:** I sort a copy and read positions `(n - 1) // 2` and `n // 2`. With an odd count they are the same position, so I need no branch. I raise an error for no readings.

**Interviewer:** Walk through 34, 8, 21, 60.

**Candidate:** In order: 8, 21, 34, 60. n is 4, so the positions are 1 and 2. They hold 21 and 34, and half of 55 is 27.5.

**Interviewer:** There are 50 million readings, and sorting takes too long.

**Candidate:** Then I use quickselect. I choose a random pivot and count how many values are below it. That tells me which side holds my position, and I throw the other side away. On average the remaining list shrinks by a constant factor, so the total is O(n).

**Interviewer:** And your two middle positions?

**Candidate:** Two calls are the simple way. Or one call for the lower position, and then one scan for the smallest value above it, with care for repeats.

## Which value sits a given share of the way through the data?
<!-- id: dc-percentile | related: dc-median, dc-iqr-outliers, dc-bootstrap -->

**Task:** Write `percentile(values, q)` for q between 0 and 100, with interpolation.

```python
def percentile(values, q):
    if not values or not 0 <= q <= 100:
        raise ValueError("need values, and q from 0 to 100")
    ordered = sorted(values)
    whole, part = divmod((len(ordered) - 1) * q / 100, 1)
    i = int(whole)
    if part == 0:
        return ordered[i]
    return ordered[i] * (1 - part) + ordered[i + 1] * part
```

```pycon
>>> percentile([15, 40, 20, 60, 35], 30)
23.0
>>> percentile([15, 40, 20, 60, 35], 50)
35
```

**How it works:** Lay the sorted values on a ruler at 0, 1, up to n - 1. The answer sits at q percent of that length. Here the ruler has length 4, and 30% of it is 1.2: past the value 20 at position 1, one fifth of the way to 35. That is 0.8 * 20 + 0.2 * 35 = 23. The sort costs O(n log n).

**Edge cases:**
- q = 100 lands exactly on the last value. Reading `ordered[i + 1]` there would run off the end, so whole positions return early.
- Libraries know many definitions. This one is the default (`linear`) of `numpy.percentile`. Spreadsheets and databases may answer differently on short lists.

**Follow-ups:**
- *Why do service teams quote the 99th percentile?* Because an average can look fine while 1 request in 100 is painfully slow.
- *Three servers have a p99 of 200, 300 and 700 ms. What is the p99 overall?* You cannot tell from these numbers. It needs the pooled requests or mergeable histograms.
- *How many values do you need for a p99?* With 50 requests, the p99 depends almost only on the slowest one. Hundreds at the very least, better thousands.

**Mock interview:**

**Interviewer:** Give me a function for the 30th percentile.

**Candidate:** I would take the percent as an argument. If the position falls between two values, do you want a mix of both or an observed value?

**Interviewer:** A mix.

**Candidate:** I sort, then compute the position as `(n - 1) * q / 100`. The whole part tells me the left neighbor and the fraction tells me how much weight the right neighbor gets.

**Interviewer:** Use 15, 40, 20, 60, 35.

**Candidate:** Sorted: 15, 20, 35, 40, 60. The position is 4 times 0.3, so 1.2. That is 80% of 20 plus 20% of 35: 16 plus 7, so 23.

**Interviewer:** My spreadsheet says something else.

**Candidate:** It may use another definition, for example positions based on n + 1. Neither is wrong. I would agree on one and write it in the documentation. With many values the difference is tiny.

**Interviewer:** What would you test?

**Candidate:** 0 gives the minimum, 100 the maximum, 50 the median, and one value gives that value for every q. Then random lists against NumPy.

## How do you average numbers that you can read only once?
<!-- id: dc-mean | related: dc-median, dc-exponential-average, dc-running-variance, stat-mean-vs-median -->

**Task:** Write one function for a list, and one for values that you can read only once.

```python
import math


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
```

```pycon
>>> mean([18, 25, 11])
18.0
>>> mean_of_stream(float(line) for line in ["18", "25", "11"])
18.0
```

**How it works:** The list version is total over count. `math.fsum` keeps track of the rounding error of each addition, while a plain loop lets those errors add up. The stream version moves the average toward each new value by a share of 1 / count of the distance, so it never stores the data. Both are O(n).

**Edge cases:**
- No values: 0 / 0 has no answer. Returning 0 would hide the problem, so raise an error.
- `None` or `nan` in the data: decide first whether to skip or to fail. One `nan` turns the whole result into `nan`.

**Follow-ups:**
- *Two servers each report a mean. How do you merge them?* Weight each mean by its count: `(n1 * m1 + n2 * m2) / (n1 + n2)`.
- *How do you give recent values more weight?* Use a constant step: `average += 0.1 * (value - average)`. See [the exponential moving average](streaming.md#how-do-you-smooth-a-series-so-that-recent-values-count-more).
- *When is the mean the wrong summary?* When a few extreme values dominate, as with incomes. Show the median next to it.

**Mock interview:**

**Interviewer:** Average a list of numbers.

**Candidate:** What should happen for an empty list?

**Interviewer:** What do you suggest?

**Candidate:** A `ValueError`. A silent 0 would look like a measurement. For the rest I divide the total by the count.

**Interviewer:** Now the values come from a socket. You see each one once, and there is no end.

**Candidate:** I keep a count and the current average. For each new value I add 1 to the count, and then I add `(value - average) / count` to the average. After 18 the average is 18. Then 25 is 7 higher, and half of 7 makes it 21.5. Then 11 is 10.5 lower, and a third of that brings it to 18.

**Interviewer:** Why not keep a total?

**Candidate:** That works too, and it is easier to read. With floats, a total that grows for months gets so large that small values lose digits when they are added. The average stays in the range of the data.

**Interviewer:** The behavior changed last week, but the average hardly moves.

**Candidate:** Each new value has weight 1 / count, which is almost nothing by now. I would use a window or a constant step, so old values fade.

## How do you measure the spread of a sample in code?
<!-- id: dc-variance | related: dc-running-variance, dc-z-score, stat-standard-error -->

**Task:** Support both conventions: divide by n for a full population, by n - 1 for a sample.

```python
import math


def variance(values, ddof=1):
    """Divide by n - ddof: ddof=1 for a sample, ddof=0 for a full
    population."""
    if len(values) <= ddof:
        raise ValueError("too few values")
    center = mean(values)
    return math.fsum((v - center) ** 2 for v in values) / (len(values) - ddof)


def std(values, ddof=1):
    return math.sqrt(variance(values, ddof))
```

```pycon
>>> visits = [3, 7, 7, 19]
>>> variance(visits, ddof=0), std(visits, ddof=0)
(36.0, 6.0)
>>> variance(visits), round(std(visits), 3)
(48.0, 6.928)
```

**How it works:** Take the gap between each value and the mean, square it, and average the squares. The root brings the result back to the unit of the data: visits, not squared visits. Here the mean is 9 and the gaps are -6, -2, -2 and 10. The squares add up to 144. Divided by 4 that is 36, divided by 3 it is 48.

**Edge cases:**
- A single value cannot show any spread within a sample. With `ddof=1` the function raises an error.
- NumPy uses `ddof=0` unless told otherwise. pandas and `statistics.stdev` use n - 1. The same data then gives 6.0 in one tool and 6.928 in the other.

**Follow-ups:**
- *What does n - 1 repair?* A bias: the gaps to the sample mean are too small on average. The reason is in [standard deviation and standard error](../statistics/descriptive.md#when-do-you-report-a-standard-deviation-and-when-a-standard-error).
- *When does the choice matter?* For small samples. With 5 values the sample version is 25% larger, with 50 values 2%.
- *How do you write it without `sum` and `math`?* Two plain loops, the first for the mean and the second for the squared gaps. For the root, see [a square root with basic arithmetic](../machine-learning/coding-tasks.md#compute-a-square-root-with-basic-arithmetic).

```python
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
```

```pycon
>>> variance_with_loops(visits, ddof=0), variance_with_loops(visits)
(36.0, 48.0)
```

- *What about `mean(x**2) - mean(x)**2`?* On paper it is the same. With floats and a large mean, both parts agree in most digits, and the subtraction leaves mostly rounding noise.

**Mock interview:**

**Interviewer:** How would you measure the spread of daily visits?

**Candidate:** With the standard deviation. Are these four days all I care about, or a sample of many days?

**Interviewer:** A sample.

**Candidate:** Then I divide by n - 1. I compute the mean, sum the squared gaps, divide, and take the root.

**Interviewer:** Do it for 3, 7, 7, 19.

**Candidate:** The mean is 36 / 4, so 9. Squared gaps: 36, 4, 4 and 100, in total 144. 144 / 3 is 48, and the root of 48 is about 6.93.

**Interviewer:** NumPy tells me 6.

**Candidate:** That is the population version: 144 / 4 is 36, with root 6. `np.std(x, ddof=1)` gives 6.93.

**Interviewer:** Most days are close to 7. Is 6.93 a useful number?

**Candidate:** It is driven by one day: 19 contributes 100 of the 144. I would report the median and the quartiles as well, and ask what happened on that day.

## Which value occurs most often, and what if several do?
<!-- id: dc-mode | related: dc-top-k-words, dc-histogram, lc-347, lc-169 -->

**Task:** Return a list with every value that occurs most often.

```python
from collections import Counter


def modes(values):
    tally = Counter(values)
    best = max(tally.values(), default=0)
    return [value for value, times in tally.items() if times == best]
```

```pycon
>>> modes(["bus", "car", "bike", "car", "bus"])
['bus', 'car']
>>> modes([]), modes([8, 5])
([], [8, 5])
```

**How it works:** `Counter` maps each value to its number of occurrences. The largest count decides who is in the result. Time and memory are O(n).

**Edge cases:**
- `max` of nothing raises an error, so `default=0` handles the empty list.
- If no value repeats, all of them come back. A caller may prefer to treat that as "no mode".
- 1, 1.0 and `True` are the same dictionary key in Python and are counted together.

**Follow-ups:**
- *`statistics.mode` exists. Why not use it?* It returns only the first of the tied values. `statistics.multimode` returns all.
- *How do you do it in one loop, without `Counter` and `max`?* Update the winners while you count. A higher count starts a new list, an equal count joins it. The winners then appear in the order in which they reached the top count:

```python
def modes_one_loop(values):
    seen, best, winners = {}, 0, []
    for value in values:
        seen[value] = seen.get(value, 0) + 1
        if seen[value] > best:
            best, winners = seen[value], [value]
        elif seen[value] == best:
            winners.append(value)
    return winners
```

```pycon
>>> modes_one_loop([1, 6, 6, 4, 1])
[6, 1]
```

- *One value fills more than half of the list. Can you find it with O(1) memory?* Yes, with Boyer-Moore voting. See [Majority Element](../coding/arrays-and-hashing/0169-majority-element/README.md).
- *What is the mode of body heights in millimeters?* Raw counts say little, because few values repeat. Round or bin the data first, and note that the answer depends on the bin width.

**Mock interview:**

**Interviewer:** Which means of transport is the most common in this survey?

**Candidate:** Could two of them be equally common?

**Interviewer:** Yes. What then?

**Candidate:** I would return a list with all winners. A single winner would depend on the row order, and nobody would see that there was a tie.

**Interviewer:** Fine. How?

**Candidate:** I count with `Counter`, take the largest count and keep the values that have it. For bus, car, bike, car, bus the counts are 2, 2 and 1, so the result is bus and car.

**Interviewer:** The answers were typed by hand.

**Candidate:** Then "Bus" and "bus " are different keys. I would strip spaces and lowercase first, and look at the rare values for spelling mistakes.

**Interviewer:** Does it scale to a billion rows?

**Candidate:** The memory depends on the number of different answers, not on the rows. For a survey with few options that is tiny, and parts of the file can be counted in parallel and added.

## How do you sort numbers into histogram bins?
<!-- id: dc-histogram | related: dc-percentile, dc-mode, stat-heavy-tails -->

**Task:** Split the range of the data into equal bins. Return the edges and the count per bin.

```python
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
```

```pycon
>>> parcels = [2, 3, 3, 5, 6, 8, 9, 14]
>>> histogram(parcels, 4)
([2.0, 5.0, 8.0, 11.0, 14.0], [3, 2, 2, 1])
```

**How it works:** Equal bins need no search. The share of the way from the minimum to the maximum, times the number of bins, is the bin number after rounding down. Multiplying before dividing keeps whole numbers exact. That is O(1) per value and O(n + bins) in total. Each bin holds its left edge but not its right one, so 5 is in the second bin.

**Edge cases:**
- The maximum gets the number `bins`, one past the end. `min` moves it into the last bin, which therefore holds both of its edges.
- If all values are equal, the width is 0 and the division fails. NumPy widens the range by 0.5 on both sides. This version raises an error.
- With floats, a value that lies exactly on an inner edge can land one bin off because of rounding. With whole numbers this code is exact, so count money in cents, not in fractions of a euro.

**Follow-ups:**
- *How many bins do you choose?* A common rule is a width of 2 * IQR / n^(1/3), from Freedman and Diaconis. It ignores extreme values, unlike a fixed count over the full range.
- *How do you handle edges of different width?* Keep the edges in a sorted list and find the bin with `bisect_right`, O(log bins) per value. Then draw count divided by width, or wide bins look too important.
- *Can two histograms be merged?* Yes, if the edges are the same: add the counts. This is why monitoring systems fix the edges in advance.

**Mock interview:**

**Interviewer:** I have parcel weights and want counts for four equal bins.

**Candidate:** Over the range of the data, or between limits you give me?

**Interviewer:** The range of the data.

**Candidate:** For 2 to 14 each bin is 3 wide. I do not search for the bin of each value. I take its distance from the minimum as a share of the range, multiply by four and drop the fraction.

**Interviewer:** Where does 14 go?

**Candidate:** The formula gives 4, and the bins are 0 to 3. That is the one value I treat separately: I cap the number at 3. So the last bin is closed on both sides. NumPy does the same.

**Interviewer:** What would you test?

**Candidate:** The counts add up to the number of values. The maximum is counted. And random floats give the same counts as NumPy. For whole numbers I count with exact fractions, because NumPy computes its edges as floats and can put a value on an edge into the neighboring bin.

**Interviewer:** One parcel weighs 900. What happens to the picture?

**Candidate:** The bins become more than 200 wide and all other parcels fall into the first. I would clip the range at a high percentile, show the rest as "above", or use bins on a log scale.
