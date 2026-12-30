# Descriptive statistics

## When is the median better than the mean?
<!-- id: stat-mean-vs-median | related: stat-mode, stat-heavy-tails, stat-standard-error -->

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
<!-- id: stat-mode | related: stat-mean-vs-median, stat-heavy-tails -->

The mode is the value that occurs most often. It is the only one of the three common averages that works for categories without an order. For a continuous variable, exact values rarely repeat, so the mode means the peak of the density or the tallest histogram bar. A dataset can have one mode, several modes or no useful mode.

**Example:** In `[S, M, M, L, M, L]` the mode is M. In `[1, 1, 2, 3, 3]` both 1 and 3 are modes.

**Follow-ups:**

- *"What do two peaks suggest?"* Often two groups mixed together, such as weekday and weekend traffic. Split the data and look at each group.
- *"Is the mode stable?"* Not for small samples. One extra value can move it, and for continuous data it depends on the bin width.

## What is covariance, and how is it related to correlation?
<!-- id: stat-covariance | related: stat-standard-error, stat-correlation-causation, stat-squared-error, ml-pca -->

Covariance measures whether two variables move together. It is positive when both tend to be above their means at the same time, and negative when one is high while the other is low. Its size depends on the units, so it is hard to read. Correlation divides the covariance by both standard deviations, which gives a unit-free number from -1 to 1.

```math
r = \frac{\text{cov}(x, y)}{s_x s_y}
```

**Example:** Hours studied `[1, 2, 3, 4, 5]` and scores `[52, 58, 61, 70, 74]` have a sample covariance of 14. Measure the time in minutes and the covariance becomes 840. The correlation is 0.99 both times.

**Follow-ups:**

- *"Does zero covariance mean independent?"* No. It only rules out a linear trend. See [uncorrelated but dependent](probability-and-distributions.md#can-two-variables-be-uncorrelated-but-dependent).
- *"Where is the covariance matrix used?"* PCA takes its eigenvectors as the main directions of spread, and the multivariate normal uses it as its shape.

## When do you report a standard deviation, and when a standard error?
<!-- id: stat-standard-error | related: stat-sample-mean, stat-confidence-interval, stat-variance-of-sum, dc-variance -->

The standard deviation says how much single values differ from each other. The standard error says how much an estimate, such as the mean, would differ from sample to sample. Report the first to describe the data and the second to show how well you know the mean. More data shrinks the standard error, but not the standard deviation. For independent values, the standard error of the mean is $s / \sqrt{n}$.

**Example:** 36 deliveries take 40 minutes on average, with a standard deviation of 12. The standard error is 12 / 6 = 2 minutes. One delivery can easily take 55 minutes, but the true mean is probably between about 36 and 44. To halve the standard error, you need 144 deliveries.

The sample variance divides the squared gaps by n - 1, not n. The gaps are measured from the sample's own mean, which sits closer to the sample than the true mean does, so dividing by n gives a value that is too small on average.

**Mock interview:**

**Interviewer:** A chart shows a mean of 40 minutes with a bar of plus or minus 2. What does the bar tell me?

**Candidate:** Nothing until the chart says what it is. If 2 is a standard deviation, almost all deliveries take 36 to 44 minutes. If it is a standard error, single deliveries may vary far more.

**Interviewer:** It is a standard error from 36 deliveries.

**Candidate:** Then the standard deviation is 2 times the root of 36, so 12 minutes. A customer should expect a wide range.

**Interviewer:** Which of the two do I promise customers?

**Candidate:** Neither. They care about a single delivery, so I would use a high percentile, such as "95% arrive within this time".

**Interviewer:** All 36 deliveries came from the same two drivers. Does that change anything?

**Candidate:** Yes. Deliveries by one driver are alike, so there is less information than 36 independent values would give. The real standard error is larger than 2.

## How can a few users dominate an average?
<!-- id: stat-heavy-tails | related: stat-mean-vs-median, stat-log-scale, stat-tail-bounds, dc-histogram -->

In a heavy-tailed distribution, rare values are so large that they decide the mean. Spending, session length and file size often look like this. The mean then jumps between samples, and a test on it has little power. First ask what the decision needs. If it needs the total, keep the mean and show how much the top users add. If it needs the usual user, use a median or another percentile. Capping values at a fixed limit makes the mean more stable, but it answers a slightly different question, so set the limit before you see the result.

**Example:** 98 customers spend 10 euros, one spends 1,000 and one 3,000. The mean is 49.80 and the median 10. The two large customers bring in 80% of the money. Without the largest one, the mean falls to 20.

**Follow-ups:**

- *"How do you spot a heavy tail?"* Sort the values and see what share of the total the top 1% holds. A plot on a log scale also shows it.
- *"Does more data fix it?"* Slowly. If the true mean is finite, the sample mean settles in the end, but it takes far more data than for a bell-shaped variable.

## When does a log scale help?
<!-- id: stat-log-scale | related: stat-heavy-tails, stat-interaction, stat-distributions -->

Use logs when differences are better described as ratios: doubling matters the same at 10 and at 1,000. Logs pull in a long right tail and turn multiplied effects into added ones. The mean of the logs, transformed back, is the geometric mean, not the ordinary mean. Logs need values above zero.

**Example:** The values 10, 20, 40, 80 and 160 double each time. Their mean is 62, and their geometric mean is 40, the middle step. On a log scale the five points are evenly spaced.

**Follow-ups:**

- *"What if some values are zero?"* Adding 1 before the log is common, but the result then depends on the unit. Modeling "zero or not" and "how much if not zero" separately is clearer.
- *"The outcome is a log and a coefficient is 0.05. What does it say?"* One more unit of the feature multiplies the outcome by exp(0.05), so it rises by about 5%.

## How can a rate rise in every group but fall overall?
<!-- id: stat-simpson | related: stat-bad-controls, stat-correlation-causation, stat-selection-bias -->

The overall rate is a weighted average of the group rates. If the weights move toward a group with a low rate, the total can fall while each group improves. This is Simpson's paradox. Which number to trust depends on the question. To judge the product, compare inside the groups or hold the mix fixed. To forecast total sales, use the overall rate.

**Example:** Visitors come from search or from ads.

| Month | Search | Ads | Overall |
| --- | --- | --- | --- |
| May | 5% of 800 | 1% of 200 | 4.2% |
| June | 6% of 400 | 1.5% of 1,600 | 2.4% |

Both sources convert better in June. The overall rate falls because ads grew from 20% to 80% of the visits.

**Mock interview:**

**Interviewer:** Conversion fell from 4.2% to 2.4% in a month. The design team says the new page is better. Who is right?

**Candidate:** Both may be. I would first split the visits by source, because the mix may have changed.

**Interviewer:** Search went from 5% to 6%, ads from 1% to 1.5%.

**Candidate:** Then each source improved, and the total fell because more visits now come from ads, which convert less. I would show the June rates with the May mix: 0.8 times 6% plus 0.2 times 1.5% is 5.1%, up from 4.2%.

**Interviewer:** So the new page caused the gain?

**Candidate:** The split does not prove that. The ads may target other people now, or June may differ from May. A randomized test of the two pages would tell.

**Interviewer:** Should I always split by group?

**Candidate:** No. If the page itself changes who ends up in a group, splitting hides part of its effect. I split by things that were fixed before the change.

## How does selection bias change an answer?
<!-- id: stat-selection-bias | related: stat-mean-filling, stat-bad-controls, stat-simpson, dc-reservoir-sampling -->

Selection bias appears when the chance of being in your data depends on the thing you measure. More data does not help: a larger biased sample is wrong with more confidence. Ask how a row got into the table, and who could never get in. Common cases are surveys that only some people answer, studies of customers who stayed, and labels that exist only for approved cases.

**Example:** 40% of 100,000 users are happy. 10% of the happy users and 30% of the unhappy ones answer a survey. Of the 22,000 answers, only 18% are happy.

**Mock interview:**

**Interviewer:** We have 22,000 survey answers and only 18% are happy. That is a large sample. Should we worry?

**Candidate:** I would first ask how many people got the survey. If 100,000 did, 78% did not answer, and unhappy people may be more eager to reply.

**Interviewer:** How would you check that?

**Candidate:** I compare people who answered with those who did not on things we know for both, such as usage and refunds. I would also pick a small random group and follow up until most of them answer.

**Interviewer:** Can't we just reweight?

**Candidate:** Weights fix differences we can see, such as age or plan. They do not fix it if, among similar users, the unhappy ones still reply more.

**Interviewer:** What is the use of the 22,000 answers then?

**Candidate:** They are good for finding which problems exist. They are poor for saying how common a problem is.
