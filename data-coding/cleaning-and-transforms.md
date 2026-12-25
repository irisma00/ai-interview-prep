# Cleaning and transforms

Put values on a common scale, deal with outliers and gaps, and build features. `mean`, `median`, `std` and `percentile` come from [`descriptive-stats.md`](descriptive-stats.md). Code: [`cleaning_and_transforms.py`](cleaning_and_transforms.py).

## How do you put a feature on a common scale without looking at the test data?
<!-- id: dc-z-score | related: dc-min-max, dc-variance, dc-iqr-outliers, ml-feature-scaling -->

**Task:** Turn values into z-scores: distances from the mean, counted in standard deviations. New data must be scaled with the numbers from the training data.

```python
def fit_standardizer(train):
    if train and min(train) == max(train):
        return train[0], 1.0            # no spread: every value maps to 0
    return mean(train), std(train, ddof=0)


def standardize(values, center, scale):
    return [(v - center) / scale for v in values]
```

```pycon
>>> center, scale = fit_standardizer([3, 7, 7, 19])
>>> center, scale
(9.0, 6.0)
>>> [round(z, 2) for z in standardize([3, 7, 7, 19], center, scale)]
[-1.0, -0.33, -0.33, 1.67]
>>> standardize([15, 27], center, scale)
[1.0, 3.0]
```

**How it works:** Two steps, as in most libraries. Fitting learns a center and a scale from the training values. Applying uses them on any values. The training values get mean 0 and standard deviation 1. New values need not: 27 is three standard deviations above the training mean. Both steps are O(n).

**Edge cases:**
- A constant feature has standard deviation 0. Here the scale becomes 1, so each training value maps to 0.
- Do not detect a constant feature with `sd == 0`. A mean of floats can be off in the last digit, and then the standard deviation is tiny but not 0. Dividing by it gives nonsense. Comparing the minimum with the maximum is exact.

**Follow-ups:**
- *Do z-scores follow a normal distribution?* Only if the data did. A skewed feature is still skewed after scaling.
- *Who benefits from scaling?* Methods that add up features or distances: k-NN, k-means, SVMs, PCA, regularized linear models, neural networks. A decision tree only compares one feature with a threshold, so nothing changes for it.
- *Where do the two numbers live in production?* Next to the model, saved together. A model with the wrong scaler fails without an error message.

**Mock interview:**

**Interviewer:** One feature runs from 0 to 5 and another from 0 to 90,000. My k-NN model is poor.

**Candidate:** The large feature decides all distances. I would standardize both: subtract the mean and divide by the standard deviation.

**Interviewer:** Write it.

**Candidate:** I write two functions. The first learns the mean and standard deviation, the second applies them. This way I cannot fit on the test data by accident.

**Interviewer:** What would go wrong if you did?

**Candidate:** The test values would influence their own scaling, so the score would come from information that the model will not have in use. The effect is often small, but it is always avoidable.

**Interviewer:** Check your code on 3, 7, 7, 19.

**Candidate:** Mean 9, standard deviation 6. So 3 becomes -1, the two 7s become about -0.33, and 19 becomes about 1.67. The four numbers add up to 0, as they should.

**Interviewer:** A feature has the same value in every training row.

**Candidate:** Its standard deviation is 0. I use a scale of 1, so the feature becomes 0 everywhere. In practice I would drop it, since it cannot help the model.

## How do you rescale values to a fixed range?
<!-- id: dc-min-max | related: dc-z-score, ml-feature-scaling -->

**Task:** Map a list linearly to a target range, 0 to 1 by default.

```python
def rescale(values, new_low=0.0, new_high=1.0):
    if not values:
        return []
    low, high = min(values), max(values)
    if low == high:
        return [new_low] * len(values)
    return [new_low + (new_high - new_low) * ((v - low) / (high - low))
            for v in values]
```

```pycon
>>> rescale([-5, 0, 15])
[0.0, 0.25, 1.0]
>>> rescale([-5, 0, 15], -1, 1)
[-1.0, -0.5, 1.0]
>>> [round(v, 3) for v in rescale([40, 55, 70, 4000])]
[0.0, 0.004, 0.008, 1.0]
```

**How it works:** `(v - low) / (high - low)` tells how far v is along the way from the smallest to the largest value. Stretch and shift that share into the new range. O(n).

**Edge cases:**
- If all values are the same, there is no way to go along. This version puts them at the lower end.
- The two extreme values define everything. In the last example, 4000 pushes the other three into the first 1% of the range.

**Follow-ups:**
- *When is this the right scaler?* When the limits are known in advance, as for pixel brightness or a percentage, or when the next step needs bounded input.
- *What do you do about outliers?* Z-scores do not solve it, because the mean and the standard deviation are also pulled by extreme values. Use the median and the IQR, which ignore how far away the extremes are:

```python
def robust_scale(values):
    middle = median(values)
    iqr = percentile(values, 75) - percentile(values, 25)
    if iqr == 0:
        raise ValueError("the middle half of the data has no spread")
    return [(v - middle) / iqr for v in values]
```

```pycon
>>> [round(v, 3) for v in robust_scale([40, 55, 70, 4000, 60, 45, 50])]
[-0.857, 0.0, 0.857, 225.429, 0.286, -0.571, -0.286]
```

- *A new value is above the old maximum. What now?* It maps above 1. Clip it, or let it pass if the model accepts it. Do not refit on live data without retraining.

**Mock interview:**

**Interviewer:** Bring these numbers between 0 and 1.

**Candidate:** I subtract the smallest and divide by the range. Should the limits come from this list or from a known scale?

**Interviewer:** From the list.

**Candidate:** Then -5, 0, 15 becomes 0, 0.25, 1. If the list is constant, I return the lower limit to avoid 0 / 0.

**Interviewer:** The column is the price of flats in thousands, and one row is a hotel for 4 million.

**Candidate:** The hotel becomes 1 and the flats all land just above 0, so their differences nearly vanish.

**Interviewer:** Use z-scores then?

**Candidate:** That has the same weakness: the hotel inflates the standard deviation. I would subtract the median and divide by the IQR. The flats then spread over a usable range and only the hotel is far out. For prices, a log transform is another good option. I would also ask whether a hotel belongs in this data.

## How do you turn categories into 0/1 columns?
<!-- id: dc-one-hot | related: dc-z-score, ml-categorical-encoding, ml-data-leakage -->

**Task:** Write one-hot encoding in two steps: learn the categories from the training data, then encode any data with them.

```python
def fit_categories(train):
    return sorted(set(train))


def one_hot(values, categories):
    place = {name: i for i, name in enumerate(categories)}
    rows = []
    for value in values:
        row = [0] * len(categories)
        if value in place:
            row[place[value]] = 1
        rows.append(row)
    return rows
```

```pycon
>>> fuels = fit_categories(["diesel", "electric", "petrol", "diesel"])
>>> fuels
['diesel', 'electric', 'petrol']
>>> one_hot(["petrol", "diesel", "hydrogen"], fuels)
[[0, 0, 1], [1, 0, 0], [0, 0, 0]]
```

**How it works:** Each category owns one column. The dictionary finds the column in O(1), so n values with c categories cost O(n * c), all of it for writing the zeros. Sorting fixes the column order, so training and serving agree.

**Edge cases:**
- A category that was not in the training data has no column. Here it becomes a row of zeros. Raising an error is the other choice.
- If you learn the categories again on new data, the columns can move and the model reads the wrong ones. No error appears.
- `sorted` fails if the column mixes text with `None`. Replace missing values with their own category first.

**Follow-ups:**
- *What do you do with 50,000 categories?* Store only the position of the 1, which is a sparse matrix. Or join rare categories into "other", or learn an embedding.
- *Why do some models drop one column?* The columns of one feature add up to 1 in each training row. In a linear model with an intercept and no regularization, the weights are then not unique.
- *Why not the numbers 0, 1, 2?* A linear model would read an order and distances into them. Trees suffer less from this.

**Mock interview:**

**Interviewer:** A column holds the fuel of a car. The model needs numbers.

**Candidate:** The fuels have no order, so I would use one column per fuel. How many different fuels are there?

**Interviewer:** Three in the training data.

**Candidate:** I sort them, give each a column, and write a 1 in the matching column. The list of categories is saved with the model.

**Interviewer:** Why saved? You can compute it from the data.

**Candidate:** The data in production is different. A batch with only petrol and electric cars would give two columns, and petrol would move from the third to the second.

**Interviewer:** A hydrogen car comes in.

**Candidate:** It gets three zeros. The model can still answer, and I count how often this happens. If it becomes common, it is time to retrain.

**Interviewer:** Next column: the postcode, with 8,000 values.

**Candidate:** One column each would be mostly zeros, and many postcodes have only a few rows. I would use the first digits, or replace the postcode with something it stands for, such as population density.

## How do you flag unusual values in a small sample?
<!-- id: dc-iqr-outliers | related: dc-percentile, dc-z-score, stat-mean-vs-median -->

**Task:** Separate the unusual values from the rest with the IQR rule.

```python
def iqr_fences(values, reach=1.5):
    q1, q3 = percentile(values, 25), percentile(values, 75)
    margin = reach * (q3 - q1)
    return q1 - margin, q3 + margin


def split_outliers(values, reach=1.5):
    """Return the values inside the fences and the values outside them."""
    low, high = iqr_fences(values, reach)
    inside = [v for v in values if low <= v <= high]
    outside = [v for v in values if not low <= v <= high]
    return inside, outside
```

```pycon
>>> times = [31, 29, 35, 33, 30, 34, 240]
>>> iqr_fences(times)
(24.5, 40.5)
>>> split_outliers(times)
([31, 29, 35, 33, 30, 34], [240])
```

**How it works:** Half of the data lies between the first and the third quartile. The length of that stretch is the IQR. Build a fence 1.5 IQRs below the first quartile and another 1.5 IQRs above the third. What lies beyond a fence is flagged. Here the quartiles are 30.5 and 34.5, so the fences stand at 24.5 and 40.5.

**Edge cases:**
- When at least half of the values are identical, the IQR may be 0 and any other value is flagged.
- For five or six values the quartiles themselves are shaky. Look at the raw numbers.

**Follow-ups:**
- *Would "more than 3 standard deviations from the mean" find 240?* No:

```pycon
>>> round(max(standardize(times, *fit_standardizer(times))), 2)
2.45
```

The value inflates the standard deviation that judges it. Among n values, no population z-score can be larger than $\sqrt{n - 1}$. For seven values that limit is 2.45, so the rule can never fire.

- *How many normal values does the IQR rule flag by mistake?* For a large sample from a normal distribution, about 0.7%. For long-tailed data it is many more, so transform with a log first.
- *What do you do with a flagged value?* Investigate. It can be a broken sensor, a wrong unit, or the most important row in the table.

**Mock interview:**

**Interviewer:** These are page load times. Which are abnormal?

**Candidate:** Is there a fixed limit, such as a promised maximum? If not, I use the quartiles of the data.

**Interviewer:** No limit.

**Candidate:** I compute Q1 and Q3 and flag what is more than 1.5 times their distance outside them. For your list the limits are 24.5 and 40.5, so 240 is flagged.

**Interviewer:** Most people would use the mean and three standard deviations.

**Candidate:** With seven values that can never flag anything. The highest possible z-score is the root of 6, about 2.45. One extreme value stretches the standard deviation along with itself. The quartiles do not care if the largest value is 240 or 24,000.

**Interviewer:** So remove 240 and move on?

**Candidate:** I would first check the log of that request. If the timer was broken, I remove it and note it. If a user really waited that long, removing it hides the thing we want to know.

**Interviewer:** On another table the rule flags 12% of the rows.

**Candidate:** Then they are not rare exceptions. The distribution probably has a long tail or two groups. I would draw a histogram and rethink the rule for that column.

## What do you do with a column that has gaps?
<!-- id: dc-fill-missing | related: dc-median, dc-group-mean, stat-mean-vs-median -->

**Task:** Replace each `None` with the median of the known values, and record which places were filled.

```python
def fill_gaps(column):
    """Return the filled column and a flag for each filled place."""
    missing = [v is None for v in column]
    if all(missing):
        return list(column), missing
    middle = median([v for v in column if v is not None])
    return [middle if gap else v for v, gap in zip(column, missing)], missing
```

```pycon
>>> filled, was_missing = fill_gaps([52, None, 48, 0, None, 900])
>>> filled
[52, 50.0, 48, 0, 50.0, 900]
>>> was_missing
[False, True, False, False, True, False]
```

**How it works:** Mark the gaps, take the median of what is known, then walk through the column once more. The known values are 0, 48, 52 and 900, with median 50. Their mean is 250, which resembles none of them.

**Edge cases:**
- Zero is a value, not a gap. `if v` treats both the same way. `is None` does not.
- Tables from files often mark gaps in other ways: `nan`, an empty string, or codes such as -999. Convert those first. `nan == nan` is false, so use `math.isnan`.
- A column with no known value stays as it is.

**Follow-ups:**
- *What is the price of this method?* The filled column looks more certain than it is: its spread shrinks, and its correlation with other columns weakens.
- *Why return the flags?* A gap can carry information. A missing "date of last login" may mean that the user never logged in. The flags can be a feature of their own.
- *What else could you do?* Fill with the median of a similar group, predict the value from the other columns, or use a model that accepts missing values, as many boosted tree libraries do.

**Mock interview:**

**Interviewer:** Two of six values are missing. What do you do?

**Candidate:** First I would like to know why they are missing. Does anybody know?

**Interviewer:** No. Just make the column usable.

**Candidate:** I fill the gaps with the median and keep a second list that marks them. The mean would be risky here: 900 pulls it to 250, although the usual values are near 50.

**Interviewer:** I would write `known = [v for v in column if v]`.

**Candidate:** That also drops the 0, because 0 counts as false. The median of 48, 52 and 900 is 52, not 50. A small error here, but in a column with many zeros it would be large. I compare with `None` explicitly.

**Interviewer:** Which data do you take the median from, in a machine learning project?

**Candidate:** From the training rows only. The validation and test rows are filled with that same number.

**Interviewer:** 80% of a column is missing.

**Candidate:** Filling would mostly invent data. I would keep only the flag, or drop the column, and compare both choices on the validation set.

## How do you smooth daily numbers in linear time?
<!-- id: dc-moving-average | related: dc-exponential-average, dc-bug-rolling-feature, dc-mean, lc-3, lc-713, lc-560 -->

**Task:** For each run of `width` neighboring values, return the average.

```python
from itertools import accumulate


def moving_average(values, width):
    if width < 1:
        raise ValueError("width must be at least 1")
    totals = [0, *accumulate(values)]
    return [(totals[end] - totals[end - width]) / width
            for end in range(width, len(totals))]
```

```pycon
>>> moving_average([8, 6, 10, 14, 2], 4)
[9.5, 8.0]
>>> moving_average([8, 6], 4)
[]
```

**How it works:** `totals[i]` is the sum of the first i values. The sum of any window is the difference between two of these totals, so each window costs O(1) and the whole list O(n). Adding up each window from scratch costs O(n * width).

**Edge cases:**
- A width below 1 makes no sense: raise an error.
- If the list is shorter than the window, the result is empty.
- n values give `n - width + 1` averages, so the result does not line up with the input. Decide whether an average belongs to the first, the middle or the last day of its window.
- For a very long list of floats the totals grow large and the differences lose digits.

**Follow-ups:**
- *How do you do it for an endless stream?* Keep the last `width` values in a `deque` and one running sum. Neighboring windows share `width - 1` values, so each step adds one value and removes one.
- *Can the average be a feature for a forecast?* Yes, if the window ends before the moment you predict. Otherwise the feature contains the answer, as in [the lag feature with a bug](#what-is-wrong-with-this-lag-feature).
- *What about a moving median?* Totals do not help. Keep the window sorted, and insert and delete with `bisect`.

**Mock interview:**

**Interviewer:** Smooth a series of daily sales with a window of four days.

**Candidate:** What do you want for the first three days, where no full window exists?

**Interviewer:** Leave them out.

**Candidate:** Then five days give two averages. The direct way sums four values for each window. For wide windows that repeats a lot of work, so I use running totals and subtract.

**Interviewer:** Show it on 8, 6, 10, 14, 2.

**Candidate:** The totals are 0, 8, 14, 24, 38, 40. The first window is 38 minus 0, so 9.5 on average. The second is 40 minus 8, which is 32, so 8.

**Interviewer:** How much do two neighboring windows have in common?

**Candidate:** All values but one: 3 of the 4. That is why sliding a single sum also works, by adding the new day and subtracting the old one. It needs less memory than my totals.

**Interviewer:** Sales have a weekly pattern. Is four a good width?

**Candidate:** No. Some windows contain a weekend and some do not, so the curve would still go up and down. With seven days, each window has every weekday once.

## What is wrong with this lag feature?
<!-- id: dc-bug-rolling-feature | related: dc-moving-average, dc-bug-class-accuracy, ml-data-leakage -->

**Task:** A model forecasts the sales of a day. One feature is the average of the `width` days before it. Offline the model is excellent, in production it is poor. Find every bug.

<!-- buggy -->
```python
def past_average(sales, width):
    features = []
    for day in range(len(sales)):
        window = sales[day - width + 1:day + 1]
        features.append(sum(window) / width)
    return features
```

<details>
<summary>Answer</summary>

**Bugs:**
1. The window ends at `day + 1`, so it contains the sales of the day itself. The feature leaks a part of the answer. In production that number does not exist yet.
2. For the first days `day - width + 1` is negative. Python counts a negative index from the end, so the slice is empty or takes the wrong days.
3. The sum is always divided by `width`, even if the window is shorter. An empty window gives 0, which looks like a day without sales.

**How to show it:** Put a jump on the last day:

<!-- buggy -->
```pycon
>>> past_average([10, 12, 14, 40], 2)
[0.0, 11.0, 13.0, 27.0]
```

The two days before the last one had 12 and 14, so the feature should be 13. The 27 already knows about the 40. The fixed code:

```python
def past_average_fixed(sales, width):
    if width < 1:
        raise ValueError("width must be at least 1")
    features = []
    for day in range(len(sales)):
        window = sales[max(0, day - width):day]
        features.append(sum(window) / len(window) if window else None)
    return features
```

```pycon
>>> past_average_fixed([10, 12, 14, 40], 2)
[None, 10.0, 11.0, 13.0]
```

**Follow-ups:**
- *Which test finds the leak without knowing the right values?* Change the sales of one day. The feature of that day must stay the same, and only later ones may move.
- *What does this look like in pandas?* `sales.rolling(2).mean()` includes the current row. `sales.shift(1).rolling(2).mean()` does not.
- *The forecast is made a week ahead. Is the fixed version enough?* No. The window must end at the day on which the forecast is made, so shift by 7 days.

**Mock interview:**

**Interviewer:** The forecast error was tiny in our tests and is five times larger in production.

**Candidate:** That sounds like a feature that knows the answer. Which features use past sales?

**Interviewer:** This one, the average of the days before.

**Candidate:** The slice ends at `day + 1`, and the end of a slice is excluded, so `day` itself is included. For 10, 12, 14, 40 and a width of 2, the last feature is 27. It should be 13, from 12 and 14.

**Interviewer:** So I end the slice at `day` and start it at `day - width`.

**Candidate:** Yes, but then look at the first days. For day 0 the start is -2, which Python reads as two before the end. I use `max(0, day - width)`, and return `None` if there is no earlier day.

**Interviewer:** Why not 0?

**Candidate:** The model would learn that a real 0 and "unknown" are the same. `None` can be filled later in a way we choose.

**Interviewer:** How do we avoid this next time?

**Candidate:** With a test that changes the target day and checks that its own features do not move. It works for every lag feature, not only for this one.

</details>
