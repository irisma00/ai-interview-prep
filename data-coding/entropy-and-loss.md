# Entropy and loss

From raw scores to probabilities and losses, and from labels to information. Code: [`entropy_and_loss.py`](entropy_and_loss.py).

## How do you compute softmax and log loss without overflow?
<!-- id: dc-softmax | related: dc-bug-softmax, dc-information-gain, dc-calibration, ml-loss-functions, ml-logistic-regression -->

**Task:** Turn a list of scores into probabilities, and compute the loss for the true class. It must work for scores of any size.

```python
import math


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
```

```pycon
>>> [round(p, 3) for p in softmax([2, 1, 0])]
[0.665, 0.245, 0.09]
>>> softmax([1002, 1001, 1000]) == softmax([2, 1, 0])
True
>>> round(log_loss([2, 1, 0], 0), 3), log_loss([800, 0], 1)
(0.408, 800.0)
```

**How it works:** Softmax raises e to each score and divides by the total. `math.exp(1002)` is too large for a float. Subtracting the same number from all scores does not change the result, because it cancels in the fraction. After subtracting the largest score, every exponent is 0 or less, so nothing overflows. O(c) for c classes.

**Edge cases:**
- Do not compute the softmax first and the logarithm after it. For the scores 800 and 0, the second probability is e^-800, which a float stores as 0, and log(0) fails. Working in logs gives the right loss, 800.
- An empty list has no largest score, and `max` raises an error.
- A target of -1 would silently pick the last class, since Python counts from the end. Reject it.
- One infinite score gives `nan`, since infinity minus infinity is undefined.

**Follow-ups:**
- *What is the version for a yes/no model?* One score, where the sigmoid gives the chance of yes. This form of the loss is safe on both sides:

```python
def binary_log_loss(score, label):
    return max(score, 0) - score * label + math.log1p(math.exp(-abs(score)))
```

```pycon
>>> round(binary_log_loss(0, 1), 3), binary_log_loss(-900, 1), binary_log_loss(900, 1)
(0.693, 900.0, 0.0)
```

- *What is the gradient of the loss with respect to the scores?* Probability minus target: p for each wrong class and p - 1 for the true one.
- *What does a temperature do?* It divides the scores before the softmax. Above 1 the probabilities become more even, below 1 the largest one grows.

**Mock interview:**

**Interviewer:** Write softmax.

**Candidate:** How large can the scores be?

**Interviewer:** Assume anything.

**Candidate:** Then I cannot use `exp` on them directly, since it overflows a little above 709. I subtract the maximum first. The scores 1002, 1001 and 1000 become 0, -1 and -2, and the result is 0.665, 0.245 and 0.09.

**Interviewer:** Why is that allowed?

**Candidate:** Subtracting c divides the numerator and the denominator by e to the c. It cancels.

**Interviewer:** Now the loss. I take minus the log of the probability.

**Candidate:** On paper yes. In floats a confident mistake gives a probability of exactly 0, and the log fails or returns infinity. I compute the log directly: score minus maximum minus the log of the sum. For 800 against 0 with the second class true, the loss is 800.

**Interviewer:** Some people add a small number such as 1e-12 inside the log.

**Candidate:** That stops the crash, but it caps the loss at about 27.6. Near the cap the gradient almost vanishes, so the worst mistakes are no longer corrected. The log version has neither problem. Libraries offer it as one function that takes raw scores.

**Interviewer:** What loss do you expect before training, with 10 classes?

**Candidate:** With roughly equal scores each class gets 0.1, so the loss is the log of 10, about 2.3. If the first value is far from that, I check the initialization or the labels.

## How do you choose a split by information gain?
<!-- id: dc-information-gain | related: dc-softmax, ml-ensembles, ml-bagging-boosting -->

**Task:** Compute the entropy of a list of labels, and how much a feature lowers it. A decision tree uses this to choose its next question.

```python
from collections import Counter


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
```

```pycon
>>> late    = [1, 1, 1, 0, 0, 0, 0, 0]
>>> snow    = ["y", "y", "y", "y", "n", "n", "n", "n"]
>>> weekday = ["mo", "tu", "mo", "tu", "mo", "tu", "mo", "tu"]
>>> round(entropy(late), 3)
0.954
>>> round(information_gain(late, snow), 3), round(information_gain(late, weekday), 3)
(0.549, 0.049)
```

**How it works:** Entropy is the average of log2(1 / share). It is 0 for one class and 1 bit for two equal classes. After a split, average the entropy of the groups, weighted by their size. The gain is the drop. Snow leaves one pure group and one with 3 of 4 late, so it tells much more than the weekday. One pass, O(n).

**Edge cases:**
- Writing c / n * log2(n / c) avoids a result of -0.0, and classes with count 0 never appear, so log(0) cannot occur.
- A feature that is different in every row, such as an order number, gets the full gain and is useless for new rows.

**Follow-ups:**
- *How do you split on a number?* Try a threshold between each pair of neighboring values and keep the best:

```python
def best_threshold(numbers, labels):
    """Return (gain, threshold) of the best rule `number <= threshold`."""
    levels = sorted(set(numbers))
    if len(levels) < 2:
        raise ValueError("need at least two different numbers")
    middles = [(a + b) / 2 for a, b in zip(levels, levels[1:])]
    return max((information_gain(labels, [x <= m for x in numbers]), m)
               for m in middles)
```

```pycon
>>> km = [40, 35, 28, 30, 12, 9, 15, 4]
>>> gain, threshold = best_threshold(km, late)
>>> round(gain, 3), threshold
(0.549, 21.5)
```

- *What does that cost?* O(n) per threshold, so O(n²). Real libraries sort once and move one row at a time from right to left while they update the counts, O(n log n).
- *Is Gini impurity better?* It is 1 minus the sum of the squared shares. It needs no logarithm and mostly picks the same splits.

**Mock interview:**

**Interviewer:** Eight deliveries, three were late. Which question should a tree ask first: snow or weekday?

**Candidate:** The one after which the groups are purest. I measure that with entropy. For 3 of 8 it is 0.954 bits.

**Interviewer:** Go on with snow.

**Candidate:** With snow, 3 of 4 were late: 0.811 bits. Without snow, none were late: 0 bits. Each group has half of the rows, so the average is 0.406, and the gain is 0.549.

**Interviewer:** And the weekday?

**Candidate:** Monday has 2 of 4 late, which is 1 bit. Tuesday has 1 of 4, 0.811. The average is 0.906, so the gain is 0.049. Snow wins.

**Interviewer:** The customer number has a gain of 0.954. Even better?

**Candidate:** No. Each customer appears once, so every group is pure by accident. For new customers the split says nothing. I would leave out ids, or use the gain ratio, which divides by the entropy of the split itself.

**Interviewer:** Can a split have a gain of 0 and still be useful?

**Candidate:** Yes, when two features only work together. If the label is 1 exactly when two switches differ, each switch alone has a gain of 0, but both together decide the label. A tree that stops at zero gain never finds that. So trees are often grown deep first and pruned later.

## What is wrong with this softmax function?
<!-- id: dc-bug-softmax | related: dc-softmax, dc-bug-class-accuracy, dc-bug-rolling-feature -->

**Task:** This function gets one row of scores per example and should return one row of probabilities per example. The loss computed from it is sometimes infinite. Find every bug.

<!-- buggy -->
```python
import math


def softmax(rows):
    total = sum(math.exp(score) for row in rows for score in row)
    return [[round(math.exp(score) / total, 2) for score in row]
            for row in rows]
```

<details>
<summary>Answer</summary>

**Bugs:**
1. `total` adds up the whole batch. Each row needs its own total, or the result depends on which other examples are in the batch.
2. `round` belongs in the display, not in the function. A probability of 0.004 becomes 0, and its logarithm is infinite.
3. `math.exp` overflows for scores above about 709.

**How to show it:** Two rows, of which the second has equal scores:

<!-- buggy -->
```pycon
>>> softmax([[2, 1, 0], [0, 0, 0]])
[[0.52, 0.19, 0.07], [0.07, 0.07, 0.07]]
```

The second row should be one third everywhere. No row adds up to 1. The fixed code uses the safe `softmax` for a single list from the first question of this page:

```python
def softmax_rows(rows):
    return [softmax(row) for row in rows]
```

```pycon
>>> [[round(p, 3) for p in row] for row in softmax_rows([[2, 1, 0], [0, 0, 0]])]
[[0.665, 0.245, 0.09], [0.333, 0.333, 0.333]]
```

**Follow-ups:**
- *Why did a test with one row pass?* With one row, the total of the batch is the total of the row.
- *What is the same bug in NumPy?* `np.exp(x) / np.exp(x).sum()` on a matrix. It needs `sum(axis=1, keepdims=True)`.
- *Does the accuracy show the wrong total?* No. Dividing a row by any positive number keeps its largest entry in place. Rounding is different: it can make two entries equal, and then the predicted class can change.

**Mock interview:**

**Interviewer:** The loss of our classifier is infinite from time to time.

**Candidate:** Infinite means the log of 0, so some probability is exactly 0. I see a `round` to two digits. Everything below 0.005 becomes 0.

**Interviewer:** I removed it. The loss is finite now and the accuracy is fine, but the loss grows with the batch size.

**Candidate:** A loss per example should not depend on the batch size. What does the function divide by? The total goes over all rows. With twice the rows, each probability is about half as large.

**Interviewer:** How would you prove it?

**Candidate:** I check that each row adds up to 1. For the rows 2, 1, 0 and 0, 0, 0 the first adds up to 0.78 and the second to 0.21.

**Interviewer:** Why did the accuracy not suffer?

**Candidate:** Within a row, all values are divided by the same number, so the largest stays the largest. With the rounding still in place, small values could tie, and the accuracy could suffer too.

**Interviewer:** Anything else before we ship?

**Candidate:** Large scores. At 1,000 the exponential overflows. I subtract the maximum of each row first. As tests I would keep three: rows add up to 1, adding 1,000 to all scores changes nothing, and a row gives the same result alone and in a batch.

</details>
