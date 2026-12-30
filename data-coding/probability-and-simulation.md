# Probability and simulation

Compute a probability exactly, draw random values, and estimate by repetition what has no easy formula. Every simulation takes its own `random.Random(seed)`, so each printed number can be reproduced. Code: [`probability_and_simulation.py`](probability_and_simulation.py).

## How do you check whether counts fit a Poisson model?
<!-- id: dc-distributions | related: dc-binomial-pmf, dc-sampling, stat-distributions, stat-overdispersion -->

**Task:** A help desk logs the number of tickets per hour. Compare the counts with a Poisson distribution of the same mean. Which model belongs to which kind of data is in [the table of distributions](../statistics/probability-and-distributions.md#which-distributions-come-up-most-and-what-does-each-one-model).

```python
import math
import statistics


def poisson_pmf(count, rate):
    """Chance of exactly `count` events. Needs rate > 0."""
    return math.exp(count * math.log(rate) - rate - math.lgamma(count + 1))


def poisson_check(counts, top=4):
    """Return variance / mean, and (count, observed share, expected share)."""
    rate = statistics.fmean(counts)
    if rate == 0:
        raise ValueError("no events")
    table = [(k, counts.count(k) / len(counts), poisson_pmf(k, rate))
             for k in range(top + 1)]
    return statistics.variance(counts) / rate, table
```

```pycon
>>> steady = [2, 0, 1, 3, 1, 2, 0, 1, 2, 4, 1, 0, 2, 1, 3, 2, 1, 0, 1, 3]
>>> bursts = [0, 0, 0, 9, 0, 1, 0, 0, 8, 0, 0, 1, 0, 0, 0, 10, 0, 1, 0, 0]
>>> sum(steady) / 20, sum(bursts) / 20
(1.5, 1.5)
>>> ratio, table = poisson_check(steady)
>>> round(ratio, 2), [(k, round(o, 2), round(e, 2)) for k, o, e in table]
(0.88, [(0, 0.2, 0.22), (1, 0.35, 0.33), (2, 0.25, 0.25), (3, 0.15, 0.13), (4, 0.05, 0.05)])
>>> ratio, table = poisson_check(bursts)
>>> round(ratio, 2), [(k, round(o, 2), round(e, 2)) for k, o, e in table]
(7.12, [(0, 0.7, 0.22), (1, 0.15, 0.33), (2, 0.0, 0.25), (3, 0.0, 0.13), (4, 0.0, 0.05)])
```

**How it works:** A Poisson has one parameter, and its variance equals its mean. So the ratio of the two should be near 1. The table then shows where the model misses. Logarithms keep the formula safe for large counts, as in the next question.

**What the result says:** Both lists have 1.5 tickets per hour. The first fits well. In the second, 70% of the hours are empty where the model expects 22%, and the ratio is 7.12. The tickets come in bursts.

**Edge cases:**
- With 20 hours the ratio is noisy. Even for true Poisson counts with this mean, about 95% of such samples lie between 0.5 and 1.7.
- A mean of 0 has no logarithm: raise an error.
- `counts.count` reads the list once per row of the table. Use a `Counter` for long lists.

**Follow-ups:**
- *What do you use for the bursts?* A negative binomial, which has a second parameter for the spread, or a rate that changes with the hour.
- *What does a ratio far below 1 mean?* The events are more regular than chance, for example because of a schedule or a limit per hour.
- *Is there a formal test?* The chi-squared test compares observed and expected counts. Join the rare counts first, so that each expected number is about 5 or more.

**Mock interview:**

**Interviewer:** We plan staff with a Poisson model of 1.5 tickets per hour. Is that reasonable?

**Candidate:** The mean alone cannot tell. May I see the hourly counts?

**Interviewer:** Mostly 0, with a 9, an 8 and a 10 in 20 hours.

**Candidate:** Then no. For a Poisson the variance is close to the mean. Here it is about seven times as large. The model also expects 22% empty hours, and you have 70%.

**Interviewer:** What goes wrong if we use it anyway?

**Candidate:** With a mean of 1.5, eight or more tickets in an hour have a chance of about 1 in 6,000. You saw that three times in 20 hours. On those days nobody would be there to help.

**Interviewer:** What could cause the bursts?

**Candidate:** One incident that makes many people write. The tickets are then not independent. I would count incidents rather than tickets, and look at the size of each incident separately.

**Interviewer:** And a ratio of 0.88, as on the other desk?

**Candidate:** That is well within the noise for 20 hours. I would accept the Poisson there and look again with more data.

## How likely are exactly k successes in n tries?
<!-- id: dc-binomial-pmf | related: dc-distributions, dc-sampling, dc-birthday, stat-expected-value -->

**Task:** On a route with 6 traffic lights, each is red with probability 1/4, independent of the others. How likely are exactly 2 red lights? Write the general function.

```python
def choose(n, k):
    if k < 0 or k > n:
        return 0
    ways = 1
    for step in range(1, min(k, n - k) + 1):
        ways = ways * (n - step + 1) // step
    return ways


def binomial_pmf(successes, trials, p):
    if not 0 <= successes <= trials:
        return 0.0
    failures = trials - successes
    return choose(trials, successes) * p ** successes * (1 - p) ** failures
```

```pycon
>>> choose(6, 2)
15
>>> round(binomial_pmf(2, 6, 0.25), 4)
0.2966
>>> round(1 - binomial_pmf(0, 6, 0.25), 4)
0.822
```

**How it works:** One specific pattern, such as red at the first two lights and green at the other four, has probability 0.25² * 0.75⁴. There are 15 patterns with two reds, and they all have the same probability. `choose` builds the 15 step by step. After each step the value is itself a binomial coefficient, so `//` never cuts off a remainder.

**Edge cases:**
- More reds than lights: probability 0.
- Large counts break the direct product. The coefficient is an exact integer of any size, but it must become a float to be multiplied, and floats end near 1.8e308:

```pycon
>>> binomial_pmf(1000, 2000, 0.5)
Traceback (most recent call last):
    ...
OverflowError: int too large to convert to float
```

- Far from the mean, the power of p can become too small for a float. The function then returns 0.0 where the true value is tiny but positive.
- Logarithms solve both. Products become sums, and `math.lgamma(n + 1)` is the logarithm of n factorial:

```python
import math


def binomial_pmf_logs(successes, trials, p):
    """Same result through logarithms, for large counts and 0 < p < 1."""
    if not 0 <= successes <= trials:
        return 0.0
    failures = trials - successes
    log_ways = (math.lgamma(trials + 1) - math.lgamma(successes + 1)
                - math.lgamma(failures + 1))
    return math.exp(log_ways + successes * math.log(p)
                    + failures * math.log1p(-p))
```

```pycon
>>> round(binomial_pmf_logs(1000, 2000, 0.5), 5)
0.01784
>>> round(binomial_pmf_logs(2, 6, 0.25), 4)
0.2966
>>> binomial_pmf(400, 1000, 0.1), f"{binomial_pmf_logs(400, 1000, 0.1):.1e}"
(0.0, '1.7e-137')
```

**Follow-ups:**
- *How likely is at least one red light?* Take the opposite: 1 - 0.75⁶, about 0.822. Adding up six terms gives the same with more work.
- *When is the binomial the wrong model?* When the lights are synchronized. Then the trials depend on each other, and very low and very high counts become more likely.
- *What does a library offer?* `scipy.stats.binom.pmf(k, n, p)`, and `math.comb(n, k)` for the coefficient.

**Mock interview:**

**Interviewer:** Six traffic lights, each red a quarter of the time. How likely is it that I stop exactly twice?

**Candidate:** I assume that the lights do not depend on each other. Two specific lights red and four green: 0.0625 times about 0.316, so roughly 0.0198. There are 6 times 5 over 2, so 15, ways to choose the two. Together about 0.297.

**Interviewer:** Write it for any numbers.

**Candidate:** One function for the number of ways and one for the probability. I avoid full factorials: I multiply and divide step by step, which keeps the numbers small and exact.

**Interviewer:** I call it with 1,000 successes in 2,000 trials and p of one half.

**Candidate:** The number of ways has about 600 digits. Python can hold it as an integer, but the multiplication with a float raises an `OverflowError`. I would switch to logarithms: add the log of the coefficient and the logs of the powers, and apply `exp` at the end. The answer is about 0.018.

**Interviewer:** How do you test the log version?

**Candidate:** For small n it must agree with the direct version. For any n, the probabilities of all counts must add up to 1. And p of 0 or 1 needs its own branch, because the log of 0 does not exist.

## How do you turn uniform random numbers into other distributions?
<!-- id: dc-sampling | related: dc-distributions, dc-weighted-sampling, stat-distributions, stat-sample-mean -->

**Task:** `rng.random()` is the only source of randomness. Draw Bernoulli, binomial, exponential and normal values.

```python
import math


def draw_bernoulli(rng, p):
    return int(rng.random() < p)


def draw_binomial(rng, trials, p):
    return sum(draw_bernoulli(rng, p) for _ in range(trials))


def draw_exponential(rng, rate):
    share = rng.random()                    # from 0 up to, not including, 1
    return -math.log(1 - share) / rate


def draw_normal(rng, center, sd):
    while True:
        x, y = 2 * rng.random() - 1, 2 * rng.random() - 1
        r2 = x * x + y * y
        # keep points inside the unit circle
        if 0 < r2 < 1:
            return center + sd * x * math.sqrt(-2 * math.log(r2) / r2)
```

```pycon
>>> from statistics import fmean, pvariance
>>> rng = random.Random(4)
>>> reds = [draw_binomial(rng, 6, 0.25) for _ in range(50_000)]
>>> round(fmean(reds), 3), round(pvariance(reds), 3)
(1.499, 1.13)
>>> gaps = [draw_exponential(rng, 0.2) for _ in range(50_000)]
>>> round(fmean(gaps), 2), round(pvariance(gaps), 1)
(4.99, 25.0)
>>> heights = [draw_normal(rng, 170, 5) for _ in range(50_000)]
>>> round(fmean(heights), 2), round(sum(165 < h < 175 for h in heights) / 50_000, 3)
(170.01, 0.686)
```

**How it works:**
- **Bernoulli:** a uniform number falls below p in a share p of all cases.
- **Binomial:** count the successes of `trials` such draws.
- **Exponential:** a share $1 - e^{-rt}$ of all waits is shorter than t. Draw the share at random and solve for t.
- **Normal:** Marsaglia's polar method. Pick a random point in the unit circle and stretch one of its coordinates by a factor that depends on the distance from the center. The stretched coordinate is a standard normal value. Points outside the circle are thrown away, about 21% of them.

Theory says mean 1.5 and variance 1.125 for the red lights, mean 5 and variance 25 for the gaps, and 68.3% of the heights within one standard deviation. The draws are close to all of these.

**Edge cases:**
- `rng.random()` can be exactly 0. The logarithm of `1 - share` is still safe, the logarithm of `share` is not.
- A shared global generator makes tests depend on their order. Pass the generator as an argument.

**Follow-ups:**
- *How do you draw from a table of weights?* With running totals and a binary search, as in [the weighted picker](#how-do-you-pick-items-in-proportion-to-their-weights).
- *Is solving for the share always possible?* The method needs the inverse of the cumulative distribution function. For the normal it has no simple formula, which is why special methods exist.
- *What would you use in practice?* `rng.expovariate`, `rng.gauss` and `rng.choices`, or NumPy's `default_rng()` for large arrays.

**Mock interview:**

**Interviewer:** Simulate the waiting time for a bus, on average 5 minutes, exponential. You only have uniform numbers.

**Candidate:** The rate is 1/5 per minute. The share of waits up to t is 1 minus e to the -t/5. If I draw that share uniformly, I can turn the equation around: t is -5 times the log of 1 minus the share.

**Interviewer:** Check it with one number.

**Candidate:** For a share of 0.5, t is 5 times the log of 2, about 3.47 minutes. That is the median. It is below the mean of 5, as I expect from a distribution with a long right tail.

**Interviewer:** How do you test the function, given that it is random?

**Candidate:** I fix a seed, draw 50,000 values, and compare the mean with 5 and the variance with 25. The mean should be within a few standard errors, and one standard error is 5 over the root of 50,000, about 0.022.

**Interviewer:** Both match. Is the sampler proven right?

**Candidate:** No, other distributions have the same mean and variance. I would also compare the quantiles, for example with a Kolmogorov-Smirnov test, or plot both curves.

## How do you pick items in proportion to their weights?
<!-- id: dc-weighted-sampling | related: dc-sampling, dc-reservoir-sampling, dc-binary-search -->

**Task:** Each item has a weight. Draw items so that one with weight 5 comes up five times as often as one with weight 1. Many draws are made from the same weights.

```python
from bisect import bisect_right
from itertools import accumulate


class WeightedPicker:
    def __init__(self, items, weights):
        if len(items) != len(weights) or min(weights, default=-1) < 0:
            raise ValueError("need one weight of at least 0 per item")
        self.items = items
        self.totals = list(accumulate(weights))
        if self.totals[-1] == 0:
            raise ValueError("at least one weight must be above 0")

    def pick(self, rng):
        target = rng.random() * self.totals[-1]
        return self.items[bisect_right(self.totals, target)]
```

```pycon
>>> from collections import Counter
>>> ads = WeightedPicker(["shoes", "books", "tea"], [5, 3, 2])
>>> ads.totals
[5, 8, 10]
>>> rng = random.Random(1)
>>> Counter(ads.pick(rng) for _ in range(10_000))
Counter({'shoes': 5023, 'books': 2957, 'tea': 2020})
```

**How it works:** Put the weights next to each other on a line of length 10. Shoes own 0 to 5, books 5 to 8, tea 8 to 10. A uniform point on the line falls into each part in proportion to its length. The running totals are sorted, so binary search finds the part. O(n) to prepare and O(log n) per draw.

**Edge cases:**
- An item with weight 0 owns no part of the line. `bisect_right` skips it, even if the target is exactly 0. `bisect_left` could return it.
- Weights do not have to add up to 1. Multiplying by the last total takes care of that.
- Negative weights would make the totals unsorted. Reject them.

**Follow-ups:**
- *How do you draw k different items?* Give each item the key `rng.random() ** (1 / weight)` and take the k largest keys. This also works on a stream, with a heap of size k.
- *Can one draw cost O(1)?* Yes, with the alias method. It splits the line into n boxes of equal size with at most two items each. Preparing it costs O(n).
- *The weights change all the time. What now?* Each change costs O(n) here. A Fenwick tree does both the change and the draw in O(log n).

**Mock interview:**

**Interviewer:** Three ads have weights 5, 3 and 2. Show them in that proportion.

**Candidate:** Random draws, or an exact rotation of ten?

**Interviewer:** Random.

**Candidate:** I build running totals, 5, 8 and 10, draw a number from 0 up to 10, and take the first total above it. 6.4 gives books, since 5 is not above it and 8 is.

**Interviewer:** Why not a list with five shoes, three books and two teas?

**Candidate:** That is fine for small whole numbers. With weights such as 0.137 or a million it does not work, and the totals always do.

**Interviewer:** An ad with weight 0 was shown once last month.

**Candidate:** I would look at the comparison. If the code looks for the first total that is at least the target, a target of exactly 0 picks a first item with weight 0. It must look for the first total strictly above the target.

**Interviewer:** How do you know that the proportions are right?

**Candidate:** I draw 10,000 times. For shoes I expect 5,000 with a standard deviation of 50. I got 5,023, which is fine. For all items together I would use a chi-squared test.

## How do you shuffle a list so that every order is equally likely?
<!-- id: dc-shuffle | related: dc-reservoir-sampling, dc-permutation-test, dc-train-test-split -->

**Task:** Return a shuffled copy, given a generator of random whole numbers.

```python
def shuffled(items, rng):
    result = list(items)
    for last in range(len(result) - 1, 0, -1):
        other = rng.randrange(last + 1)
        result[last], result[other] = result[other], result[last]
    return result
```

```pycon
>>> shuffled("abcde", random.Random(3))
['a', 'c', 'd', 'e', 'b']
```

**How it works:** This is the Fisher-Yates shuffle. Choose which item goes to the last place, among all items. Then choose for the place before it, among those that are left. That gives n * (n - 1) * ... * 1 equally likely paths, one for each order. O(n) time.

**Edge cases:**
- `other` may be equal to `last`. If an item can never stay where it is, some orders are impossible.
- Lists with 0 or 1 items skip the loop.

**Follow-ups:**
- *What is wrong with swapping each place with any place?* It looks as random, but it is not fair. For three items it has 3³ = 27 equally likely paths, and 27 cannot be split evenly among 6 orders. Go through all of them:

```python
def swap_with_any(items, picks):
    """The unfair version: place i trades with place picks[i]."""
    result = list(items)
    for spot, other in enumerate(picks):
        result[spot], result[other] = result[other], result[spot]
    return "".join(result)
```

```pycon
>>> from collections import Counter
>>> from itertools import product
>>> paths = product(range(3), repeat=3)
>>> sorted(Counter(swap_with_any("abc", picks) for picks in paths).items())
[('abc', 4), ('acb', 5), ('bac', 5), ('bca', 5), ('cab', 4), ('cba', 4)]
```

- *Is sorting by a random key fair?* Yes, if each item gets its own key once and no two keys are equal. It costs O(n log n). In SQL it is `ORDER BY random()`.
- *You need only 10 of a million items. Do you shuffle all?* No. Stop after 10 steps, or use `rng.sample`.

**Mock interview:**

**Interviewer:** Shuffle a playlist.

**Candidate:** Every order equally likely, repeats of the same artist allowed?

**Interviewer:** Yes.

**Candidate:** I go from the end to the start. For each place I pick a random position from the start up to and including that place, and swap.

**Interviewer:** Why "including"?

**Candidate:** The song may stay where it is. Without that option, the last song could never stay last, and that is one of the valid orders.

**Interviewer:** A colleague picks from the whole list at each step. Simpler, right?

**Candidate:** Simpler, but biased. With three songs there are 27 paths to 6 orders. Three orders get 5 paths and three get 4, so some orders come up 25% more often.

**Interviewer:** Would a test catch that?

**Candidate:** For three items, yes. I shuffle 60,000 times and count the six orders. A fair shuffle gives about 10,000 each, with a standard deviation of about 91. The biased one gives about 11,100 and 8,900.

**Interviewer:** Users complain that the shuffle is not random, since the same artist plays twice in a row.

**Candidate:** A fair shuffle does that often. What they want is spread, not randomness. I would shuffle each artist's songs and place them at roughly even distances with a small random shift.

## How do you measure an area with random points?
<!-- id: dc-estimate-pi | related: dc-monte-carlo-integral, dc-birthday, dc-simulation-error -->

**Task:** Find an approximate value of pi from random numbers alone.

```python
import math
import random


def estimate_pi(points, seed=0):
    rng = random.Random(seed)
    in_circle = sum(math.hypot(rng.uniform(-1, 1), rng.uniform(-1, 1)) <= 1
                    for _ in range(points))
    return 4 * in_circle / points
```

```pycon
>>> estimate_pi(10_000)
3.1236
>>> estimate_pi(1_000_000)
3.141132
```

**How it works:** A circle of radius 1 fits exactly into a square with side 2. The areas are pi and 4. A point that is equally likely to land anywhere in the square is in the circle with probability pi / 4. Count the share and multiply by 4.

**Edge cases:**
- Both coordinates must be uniform over the square. Drawing an angle and a distance puts too many points near the center.
- The accuracy improves slowly. The typical error is about 1.64 / √n: 0.016 for 10,000 points and 0.0016 for a million.

**Follow-ups:**
- *Where does 1.64 come from?* It is $4\sqrt{q(1 - q)}$ with $q = \pi / 4$, the standard deviation of one point's contribution.
- *What is this method good for, if pi is known?* The same code measures any shape for which you can ask "is this point inside?". Its error does not grow quickly with the number of dimensions, unlike that of a grid.
- *How do you speed it up?* Draw arrays with NumPy, and split the work over processes with different seeds.

**Mock interview:**

**Interviewer:** You have a random number generator and no idea what pi is. Find it.

**Candidate:** I throw points at a square with a circle in it. The share of points in the circle is the ratio of the areas, pi to 4.

**Interviewer:** How do you decide if a point is in the circle?

**Candidate:** By its distance from the center: at most 1. I draw x and y between -1 and 1 and use `math.hypot`.

**Interviewer:** With 10,000 points you get 3.1236. That is not impressive.

**Candidate:** The error is 0.018, and I expect about 0.016 for this many points. So the method works as it should, it is just slow. A million points gave 3.141132.

**Interviewer:** How many points for four correct decimals?

**Candidate:** I want an error near 0.00005. 1.64 divided by that is about 33,000, and squared it is about a billion points. I would use a series for that and keep random points for problems without a formula.

## How do you compute an integral with random numbers?
<!-- id: dc-monte-carlo-integral | related: dc-estimate-pi, dc-simulation-error, stat-expected-value -->

**Task:** Estimate the area under a function between two limits, and say how precise the estimate is.

```python
def integrate(f, low, high, points=10_000, seed=0):
    """Return the estimated integral and its standard error."""
    rng = random.Random(seed)
    width = high - low
    heights = [f(rng.uniform(low, high)) for _ in range(points)]
    error = statistics.stdev(heights) / math.sqrt(points)
    return width * statistics.fmean(heights), abs(width) * error
```

```pycon
>>> bell = lambda x: math.exp(-x * x)
>>> [round(v, 4) for v in integrate(bell, 0, 1)]
[0.7464, 0.002]
>>> [round(v, 4) for v in integrate(bell, 0, 1, points=1_000_000)]
[0.747, 0.0002]
>>> round(math.sqrt(math.pi) / 2 * math.erf(1), 4)
0.7468
```

**How it works:** The area is the width times the average height. Random points estimate the average height, and the standard error of a mean tells how far off it may be. A hundred times as many points give a tenth of the error.

**Edge cases:**
- A narrow peak is easily missed. If no point hits it, both the estimate and its standard error look fine and are wrong.
- A function that goes to infinity at a limit can have a finite area but an endless variance. The standard error then means nothing.
- Infinite limits do not work with uniform points. Substitute the variable, or draw from a distribution that covers the whole line.

**Follow-ups:**
- *How do you get more precision from the same number of points?* Spread them. Cut the range into strips and put one random point into each:

```python
def integrate_strips(f, low, high, strips=1_000, seed=0):
    rng = random.Random(seed)
    step = (high - low) / strips
    return step * sum(f(low + (i + rng.random()) * step)
                      for i in range(strips))
```

```pycon
>>> round(integrate_strips(bell, 0, 1), 5)
0.74683
```

With 1,000 points this one is off by 0.000007. The typical error of 1,000 independent points is 0.006.

- *When is this better than a grid?* In many dimensions. A grid with 10 points per axis needs 10^d points. The error of random points falls with the root of their number for any d.
- *What is importance sampling?* Draw more points where the function is large, and divide each height by the density used to draw it. The average stays right and the variance falls.

**Mock interview:**

**Interviewer:** Integrate e to the minus x squared from 0 to 1. There is no simple formula.

**Candidate:** For one dimension I would normally use a numerical rule such as Simpson's. Do you want to see random points?

**Interviewer:** Yes.

**Candidate:** The integral is the average height times the width, and the width is 1. I draw 10,000 uniform points and average the function: 0.7464, with a standard error of 0.002.

**Interviewer:** So what do you report?

**Candidate:** 0.746 plus or minus 0.004, for 95% confidence. The error function gives 0.7468, which is inside.

**Interviewer:** I need two more digits.

**Candidate:** With plain random points that costs 10,000 times as many. First I would put one point in each of 1,000 strips. This function is smooth, so the error is typically below 0.00001, with fewer points than before.

**Interviewer:** Then why does anybody use the plain version?

**Candidate:** For problems with many dimensions, such as the average payoff of a contract over 250 trading days. Strips in 250 dimensions are impossible, and the plain average still works.

## How likely is an event that is hard to calculate?
<!-- id: dc-birthday | related: dc-simulation-error, dc-binomial-pmf, dc-estimate-pi -->

**Task:** A class has 30 pupils. How likely is it that two of them have the same birthday?

```python
import random


def has_shared_birthday(rng, people):
    days = [rng.randrange(365) for _ in range(people)]
    return len(set(days)) < people


def estimate_chance(event, trials=50_000, seed=0):
    """Share of trials in which event(rng) is true."""
    rng = random.Random(seed)
    return sum(event(rng) for _ in range(trials)) / trials
```

```pycon
>>> estimate_chance(lambda rng: has_shared_birthday(rng, 30))
0.70776
```

**How it works:** `has_shared_birthday` plays one class: draw 30 days and see if the set of days is smaller than the class. `estimate_chance` repeats any yes/no experiment and returns the share of yes. Keep the two apart, and the second function works for every later question.

This problem also has an exact answer. Let the pupils enter one at a time. Each must avoid all days that are already taken:

```python
def shared_birthday_exact(people):
    return 1 - math.prod((365 - taken) / 365 for taken in range(people))
```

```pycon
>>> [round(shared_birthday_exact(people), 4) for people in (22, 23, 30)]
[0.4757, 0.5073, 0.7063]
```

**Edge cases:**
- With 366 people a match is certain when there are 365 days. That is a good test.
- The model has assumptions: 365 equally likely days, no twins. State them with the result.

**Follow-ups:**
- *Why is the number so high?* Each pair can match, and 30 pupils form 435 pairs.
- *Real births are not spread evenly. Does that raise or lower the probability?* It raises it. Crowded days make a match easier.
- *How would you simulate three people with the same day?* Count the days with a `Counter` and ask if the largest count is at least 3. The repeating part stays the same.

**Mock interview:**

**Interviewer:** 30 pupils. What is the chance of a shared birthday? You may write code.

**Candidate:** I simulate one class with 30 random days and check for a repeat. Then I do that 50,000 times and take the share.

**Interviewer:** How do you check for a repeat?

**Candidate:** I put the days in a set. If the set has fewer than 30 elements, at least two pupils share a day.

**Interviewer:** What do you get?

**Candidate:** 0.708. I can compare with the exact value: multiply 365/365, 364/365 and so on for 30 pupils, which is the chance of no match, and subtract it from 1. That is 0.7063.

**Interviewer:** The numbers differ.

**Candidate:** By about 0.0015. The standard error for 50,000 classes is about 0.002, so that is ordinary noise.

**Interviewer:** From which class size on is a match more likely than not?

**Candidate:** The exact formula gives 0.4757 for 22 and 0.5073 for 23, so from 23. I would not use the simulation for this, because its noise is close to the distance from one half.

## How do you know how far to trust a simulated number?
<!-- id: dc-simulation-error | related: dc-birthday, dc-expected-flips, dc-bootstrap, stat-confidence-interval, stat-sample-mean -->

**Task:** Five cards are dealt from a deck of 52. You win if at least two of them have the same rank. Decide by simulation if the bet is in your favor.

```python
import math
import random


def deals_a_pair(rng):
    cards = rng.sample(range(52), 5)
    return len({card % 13 for card in cards}) < 5


def chance_with_interval(event, trials, seed=0):
    share = estimate_chance(event, trials, seed)
    margin = 1.96 * math.sqrt(share * (1 - share) / trials)
    return share, share - margin, share + margin
```

```pycon
>>> [round(x, 4) for x in chance_with_interval(deals_a_pair, 1_000)]
[0.496, 0.465, 0.527]
>>> [round(x, 4) for x in chance_with_interval(deals_a_pair, 100_000)]
[0.495, 0.4919, 0.4981]
```

**How it works:** Each trial is a win or a loss, so the share of wins has the standard error $\sqrt{s(1 - s) / n}$. Going 1.96 of these to both sides gives an interval with about 95% confidence.

**What the result says:**
- With 1,000 trials the interval reaches from 0.465 to 0.527. One half is inside, so the question is still open.
- With 100,000 trials it reaches from 0.4919 to 0.4981. All of it is below one half: the bet is slightly against you.
- The exact value is 1 - (48/51)(44/50)(40/49)(36/48), about 0.4929. The second interval contains it.

Does "95%" keep its promise? Repeat the whole simulation with many seeds, for an event whose probability is known to be 0.3, and count how often the interval contains 0.3:

```python
def coverage(event, truth, trials, seeds):
    """Share of seeds whose interval contains the true value."""
    inside = 0
    for seed in range(seeds):
        _, low, high = chance_with_interval(event, trials, seed)
        inside += low <= truth <= high
    return inside / seeds
```

```pycon
>>> coverage(lambda rng: rng.random() < 0.3, truth=0.3, trials=500, seeds=1_000)
0.946
```

**Edge cases:**
- No win in n trials gives a standard error of 0, as if the result were certain. A better statement for that case: with 95% confidence the probability is below about 3 / n. Wilson's interval also handles it.
- The error bar covers random noise only. A bug in the trial, or a wrong assumption, gives a precise wrong number.

**Follow-ups:**
- *How many trials do you need for a margin of 0.01?* Solve the formula for n: $1.96^2 \cdot s(1 - s) / 0.01^2$, here about 9,600. If you have no idea of s, use 0.5, the worst case.
- *And for a margin of 0.001?* 100 times as many, about 960,000.
- *Can you stop as soon as the interval excludes one half?* That raises the error rate, because you look many times. Fix the number of trials first.

**Mock interview:**

**Interviewer:** I deal you five cards. You win if two of them have the same rank. Do you play at even odds?

**Candidate:** I estimate my chance with 1,000 simulated deals: 0.496. The 95% interval goes from 0.465 to 0.527, so I cannot say yet who is ahead.

**Interviewer:** What would settle it?

**Candidate:** More deals. The width shrinks with the root of their number. With 100,000 the interval is 0.4919 to 0.4981, entirely below one half. So I do not play.

**Interviewer:** Can you confirm that on paper?

**Candidate:** I compute the chance of five different ranks. The second card must avoid the rank of the first: 48 of 51. Then 44 of 50, 40 of 49 and 36 of 48. The product is about 0.507, so I win with probability 0.493.

**Interviewer:** A colleague draws the five cards with `rng.choices`.

**Candidate:** That can deal the same card twice, and it makes pairs more likely. The interval would be just as narrow, but around the wrong number. The error bar does not see such a mistake. Only the exact value or a second method does.

**Interviewer:** With the right code and another seed, the interval misses 0.4929.

**Candidate:** One in 20 intervals misses, even if all is right. I would run a thousand seeds and count. About 950 should contain the true value. If it is 700, the interval formula is wrong.

## How long does it take on average until a pattern appears?
<!-- id: dc-expected-flips | related: dc-simulation-error, stat-expected-value, stat-mean-vs-median -->

**Task:** You flip a fair coin until the last three flips are heads, tails, heads. How many flips does that take on average?

```python
import math
import random
import statistics


def flips_until(pattern, rng):
    recent, flips = "", 0
    while recent != pattern:
        recent = (recent + rng.choice("HT"))[-len(pattern):]
        flips += 1
    return flips


def average_with_error(trial, runs=50_000, seed=0):
    rng = random.Random(seed)
    results = [trial(rng) for _ in range(runs)]
    error = statistics.stdev(results) / math.sqrt(runs)
    return statistics.fmean(results), error
```

```pycon
>>> average, error = average_with_error(lambda rng: flips_until("HTH", rng))
>>> round(average, 2), round(error, 3)
(9.98, 0.034)
>>> average, error = average_with_error(lambda rng: flips_until("HHT", rng))
>>> round(average, 2), round(error, 3)
(7.97, 0.022)
```

**How it works:** One run keeps the last three flips as a string and stops when it equals the pattern. The estimate is the average over 50,000 runs. The standard error of an average is the standard deviation of the runs divided by the root of their number.

**What the result says:** HTH takes about 10 flips, give or take 0.07 at 95% confidence. HHT takes about 8. In any three given flips both patterns have probability 1/8, and still one takes longer. The reason is what happens after a near miss. Waiting for HHT with HH on the table, another H leaves you at HH. Waiting for HTH with HT on the table, a T sends you back to the start.

**Edge cases:**
- The loop ends only if the pattern can occur. A pattern with a letter other than H and T would run forever, so add a limit on the flips for untested input.
- Do not clear `recent` after a wrong flip. The end of a failed attempt can be the beginning of the next one.

**Follow-ups:**
- *Can you get the 10 on paper?* Call the expected number of remaining flips a at the start, b after H, and c after HT. Then a = 1 + a/2 + b/2, b = 1 + b/2 + c/2 and c = 1 + a/2. The first two give a = 2 + b and b = 2 + c, so a = 4 + c = 5 + a/2, and a = 10.
- *Is 10 also the typical number?* No. In simulation about half of all runs are done after 8 flips. A few very long runs raise the average.
- *How could you guess the order without code?* Look at how much of the pattern can be reused. HTH ends with the H it starts with, HHT ends with nothing it can reuse. For a fair coin, add 2^k for each length k at which the start of the pattern equals its end: HTH gives 2³ + 2¹ = 10 and HHT gives 2³ = 8.

**Mock interview:**

**Interviewer:** Flip a coin until you see heads, tails, heads in a row. How long does it take on average?

**Candidate:** A quick guess is 8, because three flips match with probability 1/8. But attempts overlap, so I do not trust the guess. I would simulate.

**Interviewer:** Go ahead.

**Candidate:** One run adds flips to a string, keeps the last three, and stops at the pattern. I average 50,000 runs and get 9.98 with a standard error of 0.034. The interval goes from about 9.92 to 10.05, so 8 is ruled out and 10 fits.

**Interviewer:** Then show me that it is 10.

**Candidate:** I use three states: nothing useful yet, H, and HT. From H, a second H keeps me at H and a T brings me to HT. From HT, an H finishes and a T sends me back to the start. With a, b and c for the expected flips from there: a is 2 plus b, b is 2 plus c, c is 1 plus half of a. So a is 5 plus half of a, which gives 10.

**Interviewer:** You offer a game: I pay 9 coins, and I get one coin per flip until the pattern appears. Fair?

**Candidate:** On average you get 10 for 9, so it is in your favor. But about half of the games end within 8 flips, and in those you lose. You need many games before the average shows.
