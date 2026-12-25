# Descriptive statistics

## When is the median better than the mean?
<!-- id: stat-mean-vs-median | related: stat-mode, stat-skewness, stat-variance -->

The mean is the balance point of the data: every value counts, and one extreme value can drag it far. The median only cares about order: half the values lie below it and half above, so extremes barely move it. Prefer the mean when the data is roughly symmetric or when you need a total. Prefer the median when there is a long tail and you want a typical case. A mean far above the median hints at a long right tail.

**Example:** Seven library books come back after 6, 9, 11, 14, 20, 21 and 150 days. The median is 14 days. The mean is 33 days, longer than six of the seven loans, because of one forgotten book.

**Mock interview:**

**Interviewer:** A library asks how long its loans last. Which average do you give?

**Candidate:** I would plot the loans first. A few books come back very late, so I expect a long right tail, and I would give the median. For loans of 6, 9, 11, 14, 20, 21 and 150 days that is 14 days. The mean, 33, is longer than all but one of them.

**Interviewer:** Would you ever give them the mean?

**Candidate:** Yes, for planning stock. The mean times the number of loans is the total number of days books are off the shelf. The median cannot give a total.

**Interviewer:** Could you just delete the 150?

**Candidate:** Only if it is an error, such as a return nobody scanned. If it is real, I keep it. I can report the median and say separately how many loans run very late.

**Interviewer:** And the average genre?

**Candidate:** Genres cannot be added or put in order, so there is no mean or median. I would name the mode, the genre borrowed most.

## What is the mode, and when is it useful?
<!-- id: stat-mode | related: stat-mean-vs-median, stat-histogram -->

The mode is the value that occurs most often. It is the only one of the three common averages that works for categories without an order. For a continuous variable, exact values rarely repeat, so the mode means the peak of the density or the tallest histogram bar. A dataset can have one mode, several modes or no useful mode.

**Example:** In `[S, M, M, L, M, L]` the mode is M. In `[1, 1, 2, 3, 3]` both 1 and 3 are modes.

**Follow-ups:**

- *"What do two peaks suggest?"* Often two groups mixed together, such as weekday and weekend traffic. Split the data and look at each group.
- *"Is the mode stable?"* Not for small samples. One extra value can move it, and for continuous data it depends on the bin width.

## What do variance and standard deviation measure, and why divide by n - 1?
<!-- id: stat-variance | related: stat-mean-vs-median, stat-covariance, stat-clt, ml-bias-variance -->

Both describe spread. To get the variance, take each value's distance from the mean, square it and average the squares. The standard deviation is the square root of that, so it has the same unit as the data and is easier to picture.

With a sample, the average uses n - 1 in place of n. The reason is that the true mean is unknown, so the sample mean stands in for it. The sample mean is the point that makes the sum of squared distances as small as it can be. Around the true mean the sum would be the same or larger. Dividing by n is therefore too low on average, and n - 1 (Bessel's correction) makes the variance estimate unbiased.

```math
s^2 = \frac{1}{n-1}\sum_{i=1}^{n}(x_i - \bar{x})^2
```

**Example:** A machine should fill bags with 250 g. Four bags weigh 247, 250, 252 and 255 g, so the sample mean is 251. The squared distances are 16, 1, 1 and 16, with sum 34. The sample variance is 34 / 3 = 11.33 and the standard deviation is 3.37 g. With n it would be 34 / 4 = 8.5. Measured from the true mean of 250, the squares sum to 38, which is more than 34.

**Mock interview:**

**Interviewer:** Why report a standard deviation when you already have the variance?

**Candidate:** For the unit. If I weigh bags in grams, the variance is in square grams, which means nothing to the reader. The square root brings it back to grams.

**Interviewer:** Your code divides by n minus 1. Why not n?

**Candidate:** I measured from the sample mean, not from the true mean. The sample mean minimizes the sum of squared distances for this sample, so that sum can only be equal to or smaller than the one around the true mean. Dividing by n would come out too low on average, and n minus 1 corrects it.

**Interviewer:** So every value is closer to the sample mean than to the true mean?

**Candidate:** No, that holds only for the sum of squares. With bags of 247, 250, 252 and 255 g and a true mean of 250, the second bag sits exactly on the true mean but 1 g from the sample mean.

**Interviewer:** What are the "degrees of freedom" here?

**Candidate:** The number of deviations that can vary freely. Deviations from the sample mean always add up to zero, so with four bags, three deviations determine the fourth. That leaves three.

**Interviewer:** When can you ignore the difference?

**Candidate:** With large samples. At 200 values the two versions differ by half a percent. And if the data is the full population, n is the right divisor.

**Follow-ups:**

- *"Why square the distances instead of using absolute values?"* The mean absolute deviation is a valid measure and is less sensitive to outliers. Squares are smoother to work with, and variances of independent variables add, which is why most of the theory uses them.
- *"Is the standard deviation with n - 1 unbiased too?"* No. The square root brings back a small downward bias. It is usually ignored.

## What is skewness, and why does it matter?
<!-- id: stat-skewness | related: stat-mean-vs-median, stat-histogram, stat-clt -->

Skewness measures how lopsided a distribution is. Positive (right) skew means a long tail of large values, and the mean usually sits above the median. Negative (left) skew means a long tail of small values, and the mean usually sits below the median. A symmetric distribution has skewness 0.

It matters because the mean and standard deviation describe skewed data poorly, the normal approximation needs larger samples, and extreme values can dominate a least squares fit.

**Example:** `[1, 2, 2, 3, 3, 4, 20]` has mean 5, median 3 and skewness of about 1.95. One large value creates the right tail.

**Follow-ups:**

- *"How do you handle a right-skewed variable?"* Report the median and percentiles, or take the log if all values are positive. Tree models do not need the change, because they only use the order of values.
- *"Does linear regression need unskewed inputs?"* No. The usual assumption is about the residuals, not the inputs or the raw target. A log can still help if it makes the relationship straighter.
- *"Does zero skewness mean normal?"* No. A uniform distribution also has zero skewness.

## What does a histogram show?
<!-- id: stat-histogram | related: stat-skewness, stat-mode, stat-distributions -->

A histogram splits a numeric variable into bins and draws a bar for the count in each bin. It shows the center, spread, skew, gaps, outliers and number of peaks at a glance. It differs from a bar chart, which compares separate categories.

**Example:** Page load times often show a tall peak near the typical time and a long right tail. A second small peak may point to a separate group, such as users on slow connections.

**Follow-ups:**

- *"How does the bin width change the picture?"* Bins that are too wide hide peaks. Bins that are too narrow show noise. Try several widths.
- *"What else can you use?"* A box plot to compare many groups, a density plot for a smooth curve, or an empirical cumulative plot, which needs no bins.

## How do descriptive and inferential statistics differ?
<!-- id: stat-descriptive-vs-inferential | related: stat-sampling, stat-confidence-interval, stat-p-value -->

Descriptive statistics summarize the data you have: means, medians, spreads, charts. Inferential statistics use a sample to say something about a larger population, with a measure of uncertainty: confidence intervals, hypothesis tests, regression estimates.

**Example:** "The 500 surveyed users rated the app 4.1 on average" is descriptive. "The average rating among all users is between 4.0 and 4.2, with 95% confidence" is inferential.

**Follow-ups:**

- *"What does inference need that description does not?"* An assumption about how the sample was drawn. If only happy users answered, no formula fixes the estimate.
- *"If you have data on every user, do you still need inference?"* Not to describe those users. You do if you want to speak about future users or about a cause.

## Which sampling methods are common?
<!-- id: stat-sampling | related: stat-descriptive-vs-inferential, stat-clt, stat-ab-testing -->

| Method | How it works | Good for | Risk |
| --- | --- | --- | --- |
| Simple random | Every unit has the same chance | A clean list of the population | Small groups may be missed |
| Stratified | Split into groups, sample inside each | Making sure each group is covered | Needs the group labels in advance |
| Cluster | Pick whole groups at random | Cutting cost, such as visiting 20 schools | Units in a cluster are alike, so precision drops |
| Systematic | Take every k-th unit after a random start | Streams and lists | Fails if the list has a cycle of length k |
| Convenience | Take whoever is easy to reach | Quick pilots | Biased, not valid for inference |

**Example:** 2% of users are on a rare platform. A simple random sample of 500 users contains about 10 of them. A stratified sample can take 100 from that group on purpose, then weight the groups back to their true shares.

**Follow-ups:**

- *"Does a bigger sample fix bias?"* No. It shrinks random error only. A large biased sample gives a precise wrong answer.
- *"What is selection bias?"* The way units enter the sample is related to the thing you measure. Surveying only current customers about why people leave is one case.

## What is covariance, and how is it related to correlation?
<!-- id: stat-covariance | related: stat-variance, stat-correlation-causation, stat-linear-regression, ml-pca -->

Covariance measures whether two variables move together. It is positive when both tend to be above their means at the same time, and negative when one is high while the other is low. Its size depends on the units, so it is hard to read. Correlation divides the covariance by both standard deviations, which gives a unit-free number from -1 to 1.

```math
r = \frac{\text{cov}(x, y)}{s_x s_y}
```

**Example:** Hours studied `[1, 2, 3, 4, 5]` and scores `[52, 58, 61, 70, 74]` have a sample covariance of 14. Measure the time in minutes and the covariance becomes 840. The correlation is 0.99 both times.

**Follow-ups:**

- *"Does zero covariance mean independent?"* No. It only rules out a linear trend. If x is symmetric around 0 and y = x², the covariance is 0 but y is fully determined by x.
- *"Where is the covariance matrix used?"* PCA takes its eigenvectors as the main directions of spread, and the multivariate normal uses it as its shape.
