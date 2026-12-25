# Resampling and test planning

Shuffle labels, draw from the data again, or simulate a whole experiment before it runs. `percentile`, `mean` and `median` are explained in [`descriptive-stats.md`](descriptive-stats.md). Code: [`resampling.py`](resampling.py).

## How do you test whether two groups differ by more than chance?
<!-- id: dc-permutation-test | related: dc-bootstrap, dc-sample-size, dc-shuffle, stat-p-value -->

**Task:** Twelve people fill in a form, six with the old layout and six with the new one, assigned at random. The new layout is faster on average. Could the random assignment alone produce such a gap?

```python
import random


def mean_gap(first, second):
    return abs(sum(first) / len(first) - sum(second) / len(second))


def permutation_test(first, second, rounds=10_000, seed=0):
    """Return the gap between the means and its two-sided p-value."""
    if not first or not second:
        raise ValueError("both groups need data")
    gap = mean_gap(first, second)
    cards = [*first, *second]
    rng = random.Random(seed)
    as_large = 1                                # the real split counts as one
    for _ in range(rounds):
        rng.shuffle(cards)
        fake_gap = mean_gap(cards[:len(first)], cards[len(first):])
        # equal gaps count, despite rounding
        as_large += fake_gap > gap - 1e-9
    return gap, as_large / (rounds + 1)
```

```pycon
>>> old = [41, 38, 45, 50, 43, 47]
>>> new = [36, 39, 33, 40, 42, 37]
>>> gap, p = permutation_test(old, new)
>>> round(gap, 2), round(p, 3)
(6.17, 0.022)
>>> other = [44, 40, 46, 39, 49, 42]
>>> gap, p = permutation_test(old, other)
>>> round(gap, 2), round(p, 2)
(0.67, 0.83)
```

**How it works:** Suppose the layout has no effect. Then each person would have needed the same time with either layout, and the assignment only decided who is in which group. So write the twelve times on cards, shuffle, deal two hands of six, and note the gap between the hands. After 10,000 deals you know which gaps chance produces. The fraction of deals whose gap reaches or beats the real one is the p-value.

**What the result says:** The layouts differ by 6.17 seconds. If the layout had no effect, about 2 deals in 100 would show a gap of that size. Chance alone would rarely produce it, which is evidence for an effect. In the second comparison most deals beat the real gap of 0.67, so the data shows no sign of a difference. It does not prove that there is none: six people per group can only reveal large effects.

**Edge cases:**
- A deal that ties with the real gap counts. The small tolerance protects ties from float rounding.
- The real assignment is one of the possible deals, so both counts start at 1. This also prevents a p-value of 0, which no finite number of deals can justify.
- The test uses the absolute gap, so it looks in both directions. Choose one direction only if you decided that before you saw the data.

**Follow-ups:**
- *Do you need random shuffles for twelve people?* No. There are only 924 ways to choose six of twelve, so go through all of them:

```python
from itertools import combinations


def exact_permutation_test(first, second):
    """Same p-value from every possible split. Only for small groups."""
    gap, cards = mean_gap(first, second), [*first, *second]
    splits = as_large = 0
    for chosen in combinations(range(len(cards)), len(first)):
        picked = set(chosen)
        left = [cards[i] for i in chosen]
        right = [card for i, card in enumerate(cards) if i not in picked]
        splits += 1
        as_large += mean_gap(left, right) > gap - 1e-9
    return as_large / splits
```

```pycon
>>> round(exact_permutation_test(old, new), 4)
0.0238
```

- *What if each person tried both layouts?* Then compare within each person. Under "no effect", the sign of each personal difference is a coin flip, so flip signs at random and do not mix people.
- *Does a small p-value mean that the gap matters?* No. With a million users, a gap of 0.01 seconds can have a tiny p-value. Report the size of the gap with an interval, and judge that.

**Mock interview:**

**Interviewer:** The new form took 37.8 seconds on average, the old one 44. Six people each. Is that evidence?

**Candidate:** How were the people assigned?

**Interviewer:** At random.

**Candidate:** Good, then I can imitate the assignment. I mix the twelve times, split them into two sixes, and look at the gap in the means. I repeat that 10,000 times and count how often it is at least 6.17.

**Interviewer:** You get 0.022. In plain words, for the design team?

**Candidate:** "If both layouts were equally fast, a gap this large would come up in only about 2 of 100 random splits. That is fairly good evidence that the new one is faster, but it comes from twelve people."

**Interviewer:** Can I tell them the new layout is better with 98% probability?

**Candidate:** No. The 2% is computed under the assumption of no effect. It says how surprising the data would be then. The probability that the layout is better would also need a prior belief about such changes.

**Interviewer:** They also tested the color, the font and the button text.

**Candidate:** Then I expect small p-values by accident more often. With four tests I would compare each with 0.05 / 4, so 0.0125. This one would not pass that, and I would repeat the test with more people.

**Interviewer:** Would a t-test give another answer?

**Candidate:** Probably a similar one here. The shuffle needs fewer assumptions about the shape of the data, and I can swap the mean for a median without a new formula.

## How precise is a median from nine values?
<!-- id: dc-bootstrap | related: dc-median, dc-percentile, dc-permutation-test, stat-bootstrap, stat-confidence-interval -->

**Task:** You have nine commute times in minutes. Write a bootstrap that gives a 95% interval for any statistic, and use it for the median and the mean. The idea and its limits are explained in [What is the bootstrap](../statistics/inference-and-tests.md#what-is-the-bootstrap-and-when-do-you-use-it).

```python
import random


def percentile_interval(sample, statistic, level=95, rounds=10_000, seed=0):
    if not sample:
        raise ValueError("no data")
    rng = random.Random(seed)
    results = [statistic(rng.choices(sample, k=len(sample)))
               for _ in range(rounds)]
    tail = (100 - level) / 2
    return percentile(results, tail), percentile(results, 100 - tail)
```

```pycon
>>> from descriptive_stats import mean, median
>>> commute = [22, 25, 19, 31, 27, 24, 88, 23, 26]
>>> median(commute), percentile_interval(commute, median)
(25.0, (22.0, 31.0))
>>> [round(x, 1) for x in (mean(commute), *percentile_interval(commute, mean))]
[31.7, 23.0, 46.2]
```

**How it works:** `rng.choices` draws with replacement and `rng.sample` does not, so only the first one fits here. The statistic is an argument, so the same function serves a median, a ratio or an F1. The cost is `rounds` times the cost of the statistic, plus one sort of the results.

**What the result says:** The median is known to within a few minutes. The interval of the mean is more than twice as wide, because of the day with 88 minutes: about a third of the resamples do not contain it, and others contain it two or three times.

**Edge cases:**
- `statistic` must accept repeated values and must not change its input.
- A statistic can fail on some resamples, for example an AUC when only one class was drawn. Decide whether to skip or to redraw, and count how often it happens.
- With 100 rounds, only two or three results lie beyond each end of the interval, and the ends jump from seed to seed. Use some thousands.

**Follow-ups:**
- *Does a million rounds give a shorter interval?* No. More rounds make the ends more stable. Only more data makes the interval shorter.
- *How do you make it fast?* With NumPy: draw a matrix of row numbers, `rounds` by n, and compute the statistic along each row.
- *What does a library do differently?* `scipy.stats.bootstrap` uses the BCa method by default, which corrects for bias and skew.

**Mock interview:**

**Interviewer:** Nine commute times. Write code that tells me how sure we are about the median.

**Candidate:** I would write it for any statistic: the function takes the sample and a function such as `median`. Each round draws nine values with replacement and stores the statistic.

**Interviewer:** You used `rng.choices`. Would `rng.sample` do?

**Candidate:** No. It draws without replacement, so nine of nine are always the same values. Each round would give 25, and the interval would have a width of 0.

**Interviewer:** How do you get from 10,000 medians to an interval?

**Candidate:** I take their 2.5th and 97.5th percentiles, with the percentile function I already have. That gives 22 to 31.

**Interviewer:** How do you test random code like this?

**Candidate:** A fixed seed makes it repeatable. A sample with one value must give an interval of width 0. And for the mean of 200 normal values, the result must be close to the usual interval from the standard error.

**Interviewer:** Can I tell people that 95% of commutes take 22 to 31 minutes?

**Candidate:** No, the interval is about the median and not about single days. In fact two of the nine days are outside it. For single days I would show percentiles of the data.

## How do you find the sample size for an A/B test by simulation?
<!-- id: dc-sample-size | related: dc-permutation-test, dc-simulation-error, stat-ab-testing, stat-errors -->

**Task:** 20% of visitors sign up today. How many visitors per group do you need to detect a rise to 30% in 80% of all tests?

```python
import math


def is_significant(wins_a, wins_b, size):
    """Two-sided z-test for two shares, at the 5% level."""
    pooled = (wins_a + wins_b) / (2 * size)
    error = math.sqrt(2 * pooled * (1 - pooled) / size)
    return abs(wins_a - wins_b) / size > 1.96 * error


def power(rate_a, rate_b, size, rounds=1_000, seed=0):
    """Share of simulated tests that report a difference."""
    rng = random.Random(seed)
    found = 0
    for _ in range(rounds):
        wins_a = sum(rng.random() < rate_a for _ in range(size))
        wins_b = sum(rng.random() < rate_b for _ in range(size))
        found += is_significant(wins_a, wins_b, size)
    return found / rounds
```

```pycon
>>> {size: power(0.2, 0.3, size) for size in (100, 200, 300, 400)}
{100: 0.393, 200: 0.651, 300: 0.798, 400: 0.901}
>>> power(0.2, 0.2, 300)
0.05
```

**How it works:** Pretend that the effect is real, run the planned test many times on made-up visitors, and count how often it finds the effect. That share is the power. Raise the size until it reaches 80%. The second call is the control: with no effect, the test should report one in about 5% of the runs.

**What the result says:** About 300 visitors per group are enough. With 100, six out of ten tests would miss a real rise.

**Edge cases:**
- The simulated power is itself uncertain. With 1,000 rounds and a true power of 0.8, the standard error is about 0.013, so 0.798 does not separate 295 from 305 visitors.
- If nobody or everybody signs up, the error is 0 and so is the gap. `0 > 0` is false, so the test reports nothing.

**Follow-ups:**
- *Is there a formula?* Yes, for this simple test:

```python
def size_by_formula(rate_a, rate_b):
    """Visitors per group for 80% power at the 5% level."""
    noise = rate_a * (1 - rate_a) + rate_b * (1 - rate_b)
    return math.ceil((1.96 + 0.8416) ** 2 * noise / (rate_a - rate_b) ** 2)
```

```pycon
>>> size_by_formula(0.2, 0.3), size_by_formula(0.2, 0.25)
(291, 1092)
```

- *Then why simulate?* Because the simulation also covers plans without a formula: several looks at the data, visitors who come back, a skewed metric, or a permutation test at the end.
- *Half the effect needs how many visitors?* About four times as many, since the gap is squared. Here it is 1,092 against 291.

**Mock interview:**

**Interviewer:** We want to test a new sign-up page. How long should it run?

**Candidate:** What is the sign-up rate now, which rise would matter to you, and how many visitors come per day?

**Interviewer:** 20%, a rise to 30%, and 100 visitors per day in total.

**Candidate:** I simulate the test. I draw 300 visitors per group, one at 20% and one at 30%, run the significance test, and repeat 1,000 times. It finds the difference in about 80% of the runs. 600 visitors are six days, so I would run one full week.

**Interviewer:** How do I know that your simulation is right?

**Candidate:** Two checks. With 20% in both groups it reports a difference in 5% of the runs, as it should. And the standard formula gives 291 per group.

**Interviewer:** My boss wants to look every day and stop at the first significant result.

**Candidate:** I can put that rule into the simulation, with no real effect. The share of false alarms then rises well above 5%, because each look is another chance. If daily looks are needed, I would use a sequential design with stricter limits.

**Interviewer:** The true rise may be only 5 points.

**Candidate:** Then we need about 1,100 per group, or 22 days. With 300 per group we would find it in only about 3 of 10 tests. I would agree on the smallest rise worth shipping before we start.
