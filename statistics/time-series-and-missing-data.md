# Time series and missing data

## Why is an interval from daily data often too narrow?
<!-- id: stat-autocorrelation | related: stat-clustered-data, stat-standard-error, stat-forecast-baseline, dc-moving-average -->

Neighboring days are alike: a high day often follows a high day. The usual standard error assumes independent values, so it counts the same information several times. If the correlation between neighbors is φ and fades in steps of φ, φ², φ³, the variance of the mean is larger by a factor of about $(1 + \varphi) / (1 - \varphi)$.

**Example:** With φ = 0.6, the factor is 1.6 / 0.4 = 4. So 100 days are worth about 25 independent ones, and the interval should be twice as wide.

**Follow-ups:**

- *"How do you see it?"* Plot the correlation of the series with itself, shifted by 1, 2, 3 and more days. A peak at 7 shows a weekly pattern.
- *"What do you do about it?"* Remove trend and weekly pattern first. Then use a block bootstrap, which resamples runs of days, or Newey-West standard errors.
- *"Does it matter for model evaluation?"* Yes. The errors of neighboring days are alike too, so an interval for the test error needs the same care.

## Which baseline must a forecast beat?
<!-- id: stat-forecast-baseline | related: stat-autocorrelation, stat-r-squared, dc-exponential-average, ml-lstm -->

At least the simplest rule that fits the pattern of the data. Without a trend or season, repeat the last value. With a weekly pattern, repeat the value from a week ago. Then try exponential smoothing, which weights recent values more, and ARIMA, which models how a value depends on past values and past errors. A complex model is worth its cost only if it beats these on later data.

**Example:** Last week's sales on three days were 120, 130 and 125. This week they are 126, 128 and 131. Repeating last week gives errors of 6, 2 and 6, so a mean absolute error of 4.7. A neural network with an error of 4.6 is hardly worth it.

**Mock interview:**

**Interviewer:** My model predicts daily sales with an error of 4.6. Good?

**Candidate:** I need something to compare it with. What do you get if you repeat the same day of last week?

**Interviewer:** 4.7.

**Candidate:** Then the model adds almost nothing. I would check if it uses more than the weekly pattern, for example holidays, prices or weather.

**Interviewer:** How should I test it?

**Candidate:** Move through time. Train up to a day, forecast the next week, move the day forward, and repeat. A random split would let the model see the future.

**Interviewer:** The errors are small on average, but we still run out of stock.

**Candidate:** The average treats a forecast that is too high and one that is too low the same way. If running out costs more, I would forecast a high quantile, such as the 90th percentile of demand.

## What goes wrong when you fill gaps with the mean?
<!-- id: stat-mean-filling | related: stat-selection-bias, stat-uncorrelated, stat-standard-error, ml-data-leakage, dc-fill-missing -->

Every filled row gets the same value, so the column looks less spread out than it is. Its correlation with other columns shrinks. The standard error also comes out too small, because the filled rows count as real data. This happens even if the gaps are pure chance. If the gaps are linked to the values, the mean itself is wrong too: for example, high earners skip the income question.

**Example:** A simulation with two columns that correlate at 0.80. 40% of the first column is removed at random and then filled in three ways:

| Filled with | Standard deviation | Correlation |
| --- | --- | --- |
| Nothing removed | 1.00 | 0.80 |
| The mean | 0.77 | 0.62 |
| A prediction from the other column | 0.93 | 0.86 |
| That prediction plus random noise | 1.00 | 0.80 |

The mean hides part of the link. A bare prediction makes the link look too strong, because the filled points lie exactly on the line. Noise fixes both numbers, but a single filled copy still makes the standard error too small.

**Mock interview:**

**Interviewer:** A colleague filled 40% of a column with its mean and now reports a correlation of 0.62. Do you trust it?

**Candidate:** No, it is probably too low. The filled rows carry no information about the link, but they count as rows. If the gaps are random, I would first compute it on the complete rows.

**Interviewer:** Why fill at all, then?

**Candidate:** With gaps in many columns, few rows are complete. And if the gaps depend on another column, the complete rows are not a fair sample.

**Interviewer:** What would you do for a report with intervals?

**Candidate:** Predict each gap from the other columns, add random noise, and do this several times. The spread between the copies shows how much the gaps add to the uncertainty.

**Interviewer:** And for a classifier?

**Candidate:** There I care about the score on new data. The mean plus a column that says "was missing" may be good enough, and the second column can be a useful signal. I compute the mean on the training rows only.
