# Time series and missing data

## How can you tell that a time series is seasonal?
<!-- id: stat-seasonality | related: stat-smoothing-vs-arima -->

Seasonality is a pattern that repeats with a fixed period, such as every 7 days or every 12 months. Check it in this order:

1. Plot the series. Then overlay the cycles, for example one line per week.
2. Plot the autocorrelation function (ACF). Seasonality of period m gives peaks at lags m, 2m, 3m.
3. Decompose the series into trend, seasonal part and remainder, for example with STL, and see how large the seasonal part is.
4. If the period is unknown, look for peaks in a periodogram.

**Example:** Daily visits drop every weekend. The ACF shows peaks at lags 7, 14 and 21, so the period is 7 days.

**Follow-ups:**

- *"Why remove the trend first?"* A strong trend makes the autocorrelation high at every lag and hides the seasonal peaks. Differencing or detrending fixes that.
- *"Is a cycle the same as a season?"* No. A season has a fixed, known length. A business cycle rises and falls without a fixed length.
- *"What does multiplicative mean?"* The seasonal swing grows with the level of the series. Taking the log turns it into an additive one.

## How do exponential smoothing and ARIMA differ?
<!-- id: stat-smoothing-vs-arima | related: stat-seasonality, stat-linear-regression, ml-lstm -->

Exponential smoothing forecasts from a weighted average of past values, where recent values count more and the weights fall by a constant factor. Extended versions add a trend and a season (Holt-Winters). ARIMA models the autocorrelation: it differences the series until it is stationary, then predicts from past values (AR) and past errors (MA).

| | Exponential smoothing | ARIMA |
| --- | --- | --- |
| Describes | Level, trend, season | Autocorrelation |
| Stationary data | Not needed | Needed after differencing |
| Setup | Few choices | Orders p, d, q, plus seasonal ones |
| Outside inputs | Not in the basic form | Yes, as ARIMAX |

Neither wins everywhere. Compare them on held-out recent data.

**Example:** With smoothing weight 0.5 and values 10, 12, 14, the level starts at 10, moves to 0.5 × 12 + 0.5 × 10 = 11, then to 0.5 × 14 + 0.5 × 11 = 12.5. The next forecast is 12.5. It lags behind the rising data, which is why a trend term exists.

**Follow-ups:**

- *"What does stationary mean?"* The mean, the variance and the autocorrelation do not change over time. The augmented Dickey-Fuller test checks for one common way to break that, a unit root.
- *"How do you validate a forecast?"* Train on the past and test on the period after it, then roll the cut-off forward. Shuffled cross-validation leaks the future.
- *"What baseline do you use?"* The last value, or the value one season ago. Many models fail to beat it.

## Which types of missing data are there?
<!-- id: stat-missingness | related: stat-drop-missing, stat-imputation, stat-sampling -->

The type depends on why the value is missing.

| Type | Meaning | Example |
| --- | --- | --- |
| MCAR, missing completely at random | The reason is unrelated to any data | A sensor battery dies at random |
| MAR, missing at random | The reason depends only on data you have | Younger users skip the income question, and you know their age |
| MNAR, missing not at random | The reason depends on the missing value itself | People with high incomes skip the income question |

It matters because dropping rows is unbiased in general only under MCAR. Good imputation handles MAR. MNAR needs a model of why values are missing, or new data.

**Example:** If high earners skip the question, the average of the answers is too low, and filling gaps with that average keeps it too low.

**Follow-ups:**

- *"How do you tell which type you have?"* Compare rows with and without the missing value. If other columns differ, it is not MCAR. Data alone cannot separate MAR from MNAR, so ask how the data was collected.
- *"Can the gap itself be useful?"* Yes. An indicator column for "was missing" often helps a predictive model, for example when no lab test was ordered because the patient seemed healthy.

## When is it fine to drop rows or columns with missing values?
<!-- id: stat-drop-missing | related: stat-missingness, stat-imputation -->

Drop rows when few are affected and the values are missing completely at random. Then you lose some precision but add no bias. Drop a column when most of it is empty and it carries little signal. Drop rows whose target is missing in supervised learning, since they cannot be scored.

Do not drop when missing rows form a pattern, when a lot of data would go, or when the model must handle gaps in production anyway.

**Example:** 20 columns each miss 5% of values, independently. Dropping every row with a gap keeps only 0.95²⁰ = 36% of the rows.

**Follow-ups:**

- *"Is there a safe percentage?"* No fixed one. 5% is often quoted, but 2% missing in the group you care about can be worse than 20% at random.
- *"What do you check after dropping?"* Compare the kept and dropped rows on the other columns. A clear difference means the result no longer describes the original population.

## Which imputation methods are there, and what are the trade-offs?
<!-- id: stat-imputation | related: stat-missingness, stat-drop-missing, ml-cross-validation -->

| Method | Advantage | Weakness |
| --- | --- | --- |
| Mean, median or mode | Fast and simple | Shrinks variance, weakens correlations |
| Constant plus an indicator column | Keeps the fact that it was missing | The constant can mislead linear models |
| Forward fill | Natural for slowly changing series | Wrong after sudden changes |
| K nearest neighbors | Uses similar rows | Slow on large data, needs scaling |
| Regression or another model | Uses relations between columns | Values look too certain |
| Multiple imputation | Carries the uncertainty into the result | More work, several datasets to combine |

**Example:** `[10, 20, 30, 40, 50]` has a sample standard deviation of 15.8. Add three missing values filled with the mean, 30, and it drops to 12.0. The data looks less spread out than it is.

**Follow-ups:**

- *"When do you fit the imputer?"* On the training data only, inside each cross-validation fold. Using test rows leaks information.
- *"Why median over mean?"* It is safer for skewed columns and columns with outliers.
- *"Do all models need imputation?"* No. Gradient boosting libraries such as XGBoost and LightGBM handle missing values directly.
