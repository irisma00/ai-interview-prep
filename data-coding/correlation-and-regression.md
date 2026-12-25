# Correlation and regression

Measure how two lists relate, then draw a line through them. Code: [`correlation_and_regression.py`](correlation_and_regression.py).

## How do you compare the directions of two vectors?
<!-- id: dc-cosine | related: dc-pearson, dc-matmul, nlp-embeddings, nlp-tfidf -->

**Task:** Compare the directions of two vectors, given as lists.

```python
import math


def dot(u, v):
    if len(u) != len(v):
        raise ValueError("the lists must have the same length")
    return sum(a * b for a, b in zip(u, v))


def cosine(u, v):
    size = math.hypot(*u) * math.hypot(*v)
    product = dot(u, v)
    return product / size if size else 0.0
```

```pycon
>>> cosine([3, 4], [6, 8]), cosine([3, 4], [4, 3])
(1.0, 0.96)
>>> cosine([3, 4], [4, -3]), cosine([3, 4], [-3, -4])
(0.0, -1.0)
```

**How it works:** `dot` grows with the length of both vectors and with how well they line up. Dividing by both lengths leaves only the second part, a number from -1 to 1. `math.hypot(*u)` is the length of u. One pass over the d numbers of each vector: O(d).

**Edge cases:**
- The zero vector points nowhere. The true answer is undefined, and this version says 0.
- `zip` stops at the shorter list without a word. `dot` therefore checks the lengths.
- Rounding can lead to 1.0000000000000002. Limit the value to the range -1 to 1 before you ask for the angle.

**Follow-ups:**
- *What if you search for the best match among many vectors?* Divide each stored vector by its length once. Afterwards the cosine is a dot product, and a matrix product scores the whole collection.
- *Cosine or Euclidean distance?* For vectors of length 1 both give the same ranking, because the squared distance is 2 - 2 * cosine.
- *What does cosine ignore?* Size. A user who rated 2 films and one who rated 200 can look the same. If the size matters, use the dot product.

**Mock interview:**

**Interviewer:** How similar are the vectors (3, 4) and (4, 3)?

**Candidate:** Do you care about their direction, or also about their length?

**Interviewer:** Direction.

**Candidate:** Then cosine similarity. The dot product is 12 plus 12, so 24. Both lengths are 5. 24 / 25 is 0.96, so they point in almost the same direction.

**Interviewer:** What can fail in your function?

**Candidate:** Lists of different length and a vector of zeros. I raise an error for the first. For the second I return 0 and say so in the documentation.

**Interviewer:** I have 5 million stored vectors and one query at a time.

**Candidate:** I scale the stored vectors to length 1 in advance and multiply the matrix with the scaled query. If that takes too long, I use an approximate index such as HNSW. It looks at a small part of the vectors and may miss a few true neighbors.

**Interviewer:** How would you know how many it misses?

**Candidate:** I take a few hundred queries, compute the exact top 10 by brute force, and measure which share the index returns.

## How closely do two lists follow a straight line?
<!-- id: dc-pearson | related: dc-spearman, dc-cosine, dc-fit-line, dc-variance -->

**Task:** Measure how closely two lists follow a straight line, from -1 to 1.

```python
def deviations(values):
    center = sum(values) / len(values)
    return [v - center for v in values]


def pearson(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("the lists must have the same length")
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        raise ValueError("each list needs at least two different values")
    return cosine(deviations(xs), deviations(ys))
```

```pycon
>>> practice, mistakes = [2, 4, 6, 8, 10], [9, 7, 8, 3, 3]
>>> round(pearson(practice, mistakes), 3)
-0.894
>>> pearson([-3, -1, 1, 3], [3, 1, 1, 3])
0.0
```

**How it works:** Shift both lists so that their mean is 0, then take the cosine of the two shifted lists. A positive product means that both values are on the same side of their means. In the example, more practice goes with fewer mistakes: the products add up to -32, and -32 / (√40 * √32) is about -0.894.

**Edge cases:**
- A list with one repeated value does not vary, so there is nothing to correlate. This function raises an error, where NumPy warns and returns `nan`.
- The second example is y = |x|. y is fully determined by x, but the falling half cancels the rising half.

**Follow-ups:**
- *What changes if you convert minutes to hours?* Nothing. Shifting or stretching a list by a positive factor does not change the correlation.
- *When do you prefer Spearman?* For curved relations that always go up or always go down, and for data with outliers. It is [Pearson on the ranks](#how-do-you-measure-a-trend-that-is-not-a-straight-line).
- *Cities with more cafes have more traffic accidents. What do you conclude?* That both grow with population. Correlation alone cannot tell a cause from a shared cause.

**Mock interview:**

**Interviewer:** Is there a link between practice hours and mistakes?

**Candidate:** I would plot the points first. For one number, I use the Pearson correlation, if a straight line is a fair description.

**Interviewer:** Assume it is. How do you compute it?

**Candidate:** I subtract the mean from each list. Then I multiply pairwise and add, and divide by the lengths of the two shifted lists. It is the cosine similarity after centering.

**Interviewer:** You get -0.894. Interpret it.

**Candidate:** Strong and negative: people with more practice make fewer mistakes. Its square is 0.8, so a line explains 80% of the variation in mistakes. With five people this is uncertain.

**Interviewer:** Another pair of columns gives exactly 0. Nothing there?

**Candidate:** No straight-line trend. There can still be a curve. For x from -3 to 3 and y as the absolute value of x, the correlation is 0 although x decides y.

**Interviewer:** And if one column never changes?

**Candidate:** Then the formula is 0 / 0. I raise an error. Returning 0 would claim that there is no relation, and we do not know that.

## How do you measure a trend that is not a straight line?
<!-- id: dc-spearman | related: dc-pearson, dc-ndcg, stat-covariance -->

**Task:** Compute the Spearman correlation. Tied values share the average of their ranks.

```python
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
```

```pycon
>>> ranks([30, 10, 20, 20])
[4.0, 1.0, 2.5, 2.5]
>>> dose, growth = [1, 2, 3, 4, 5, 6], [2, 3, 5, 9, 40, 300]
>>> round(pearson(dose, growth), 3), round(spearman(dose, growth), 3)
(0.724, 1.0)
```

**How it works:** Replace each value by its place in the sorted order, then take the Pearson correlation of the places. Only the order matters, so any curve that always rises gives 1. Equal values form a run in the sorted order. A run from position `start + 1` to `end` gets the average of the two. The sort costs O(n log n).

**Edge cases:**
- Ties need the average rank. If ties are ranked by their position in the file, the result changes with the order of the rows.
- The short formula 1 - 6 * sum(d²) / (n * (n² - 1)) is only exact without ties.
- `nan` is not equal to anything, itself included, so it has no place in an order. Reject it.
- A constant list has equal ranks everywhere, so `pearson` raises an error.

**Follow-ups:**
- *When is Spearman close to 0 although x decides y?* When the curve goes up and then down, such as y = x² around 0.
- *What is Kendall's tau?* It counts pairs: the share of pairs in the same order minus the share in the opposite order. It is easier to interpret, and usually smaller in size.
- *Where does this appear in machine learning?* When a metric is compared with human ratings. The scales differ, so only the order is compared.

**Mock interview:**

**Interviewer:** Growth rises with the dose, but the Pearson correlation is only 0.72. Why?

**Candidate:** Pearson measures how close the points are to a line. Here the last value is 300 and the one before it 40, so the curve bends sharply.

**Interviewer:** I only want to know if more dose means more growth.

**Candidate:** Then I use the ranks. Both lists always go up, so the ranks are 1 to 6 in both, and the Spearman correlation is 1.

**Interviewer:** Two plants have the same growth. Which rank do they get?

**Candidate:** Both get the average of the places they fill. For 10, 20, 20, 30 the two 20s fill places 2 and 3, so each gets 2.5.

**Interviewer:** What if the 300 was a typing error and should be 30?

**Candidate:** The rank falls from 6 to 5, and the 40 rises to 6. Spearman goes from 1 to about 0.94. An extreme value can only move by places, so its influence is limited.

**Interviewer:** You have 1.0 from six plants. Is the effect proven?

**Candidate:** If there were no link, a perfect order in one given direction would have a chance of 1 in 720. So chance is unlikely. Whether the dose is the cause depends on how the doses were assigned.

## How do you find the least-squares line through some points?
<!-- id: dc-fit-line | related: dc-pearson, dc-regression-metrics -->

**Task:** Find the slope and intercept with the smallest sum of squared errors.

```python
def fit_line(xs, ys):
    if len(xs) != len(ys) or len(set(xs)) < 2:
        raise ValueError("need equal lengths and two different x values")
    dx = deviations(xs)
    slope = dot(dx, ys) / dot(dx, dx)
    return slope, (sum(ys) - slope * sum(xs)) / len(xs)
```

```pycon
>>> hours, battery = [0, 2, 3, 7], [10, 7, 5.5, -0.5]
>>> fit_line(hours, battery)
(-1.5, 10.0)
```

**How it works:** The slope compares how y moves with x to how x moves at all. Centering x is enough: the mean of y cancels, because the centered x values add up to 0. The intercept makes the errors add up to 0. One pass, O(n).

Gradient descent reaches the same line in many small steps:

```python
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
```

```pycon
>>> [round(v, 4) for v in descend_line(hours, battery)]
[-1.5, 10.0]
>>> [round(v, 4) for v in descend_line(hours, battery, rate=0.001)]
[-0.6224, 5.5839]
>>> [f"{v:.0e}" for v in descend_line(hours, battery, rate=0.1, steps=50)]
['-1e+17', '-2e+16']
```

Each point pushes the line toward itself. A point above the line pushes the intercept up, and it pushes the slope in proportion to its x. The average push, times the learning rate, is one step. The three runs show a good rate, a rate that is too small to arrive in 1,000 steps, and one that overshoots further each time.

**Edge cases:**
- All points on one vertical line: no slope exists, so raise an error. A single point is the same case.
- The largest safe rate depends on the scale of x. Here it is about 0.06. With x in minutes and not hours, it would be far smaller.

**Follow-ups:**
- *Who needs gradient descent if there is a formula?* Models without a formula, such as neural networks, and data that does not fit in memory.
- *Could it stop at the wrong line?* The squared error of a line has a single valley if x varies. With a small enough rate and enough steps it reaches the bottom.
- *How good is the fit?* R-squared compares the squared errors of the line with those of a flat guess at the mean of y. At 1 the line hits every point, at 0 it is no better than the flat guess. On new data it can be negative:

```python
def r_squared(actual, predicted):
    if len(actual) != len(predicted) or len(set(actual)) < 2:
        raise ValueError("need equal lengths and two different actual values")
    misses = [a - p for a, p in zip(actual, predicted)]
    spread = deviations(actual)
    return 1 - dot(misses, misses) / dot(spread, spread)
```

```pycon
>>> week, stock = [0, 1, 2, 3, 4], [9, 8, 6, 6, 1]
>>> slope, intercept = fit_line(week, stock)
>>> round(slope, 3), round(intercept, 3)
(-1.8, 9.6)
>>> round(r_squared(stock, [slope * w + intercept for w in week]), 3)
0.853
```

- *Can you fit it from running sums, without a second pass for the means?* Yes, with four sums. They can be updated point by point and added across machines:

```python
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
```

```pycon
>>> [round(v, 3) for v in fit_line_from_sums(zip(week, stock))]
[-1.8, 9.6]
>>> late = [1.7e9 + w for w in week]
>>> round(fit_line(late, stock)[0], 3)
-1.8
>>> round(fit_line_from_sums(zip(late, stock))[0], 3)
0.011
```

The last result is wrong. Unix timestamps have squares with 19 digits, a float keeps about 16, and `spread` is a small difference of two such numbers. Subtract the first timestamp from each x before summing. Rounding is also why the code compares the smallest and the largest x: for seven points at x = 0.7, `spread` is tiny but not 0.

- *What does one outlier do?* Squaring gives it a lot of influence, above all at the far left or right. Absolute errors or the Huber loss reduce that.

**Mock interview:**

**Interviewer:** Battery level against hours of use. Fit a line.

**Candidate:** Least squares, predicting the level from the hours?

**Interviewer:** Yes.

**Candidate:** I subtract the mean from the hours. The slope is the dot product of the centered hours and the levels, over the dot product of the centered hours with themselves. For your four points the slope is -1.5 per hour and the intercept is 10.

**Interviewer:** Prove that it is right.

**Candidate:** The points lie on 10 minus 1.5 times the hours, so all four errors are 0. For noisy data I would compare with `numpy.polyfit` and check that the errors add up to 0.

**Interviewer:** Solve it by gradient descent.

**Candidate:** I start with slope 0 and intercept 0. In each step I compute the miss for each point, y minus the prediction. The intercept moves by the rate times twice the average miss. The slope uses the average of miss times x.

**Interviewer:** After a few steps you see values like 1e16.

**Candidate:** The rate is too high, so each step lands further away on the other side. I lower it until the loss falls steadily. Standardizing x also helps, because slope and intercept then react on a similar scale.

**Interviewer:** And if it is stable but wrong?

**Candidate:** Then it may not be finished. With rate 0.001 and 1,000 steps I get a slope of -0.62. I would plot the loss: if it still falls at the end, I need more steps or a higher rate.
