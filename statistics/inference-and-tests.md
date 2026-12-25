# Inference and hypothesis tests

## What does the central limit theorem say?
<!-- id: stat-clt | related: stat-confidence-interval, stat-normal, stat-bootstrap -->

Take many random samples of size n and compute the mean of each one. The central limit theorem describes how those means spread out: for large n they follow a nearly normal curve, even if single values do not. The curve is centered at the true mean and its width is the standard error, σ / √n. The values must be independent and have a finite variance. Because of this, tests and intervals for a mean work on data that is far from bell-shaped.

**Example:** One die roll is uniform: every face is equally likely. The average of 50 rolls is close to normal, centered at 3.5 with a standard error of 1.708 / √50 = 0.24.

**Mock interview:**

**Interviewer:** Why can you put a normal-based interval around the average of dice rolls? A die is not normal.

**Candidate:** The interval is about the average, not about one roll. If I repeat the experiment of 50 rolls again and again, the averages pile up in a bell shape around 3.5. Its width is σ over the square root of n, here about 0.24.

**Interviewer:** If I roll a million times, does the histogram of the rolls become a bell?

**Candidate:** No, it stays flat, with about a sixth of the rolls on each face. More rolls only make the average more precise.

**Interviewer:** Is n equal to 30 enough?

**Candidate:** For a symmetric variable such as a die, even 10 is fine. For moderate skew, 30 is a common guide. For revenue per user, where a few people spend most of the money, it can take thousands. I can check by simulation: resample the data and look at the shape of the means.

**Interviewer:** When does it break?

**Candidate:** With dependent values, σ over √n is the wrong width. Strongly related measurements carry less information than their count suggests. And with infinite variance, as in a Cauchy distribution, the average never settles down.

## What is a confidence interval, and how do you read it?
<!-- id: stat-confidence-interval | related: stat-clt, stat-bootstrap, stat-p-value, stat-bayesian-vs-frequentist -->

A confidence interval gives a range of plausible values for an unknown quantity, computed from a sample. For a mean with a large sample, the central limit theorem gives:

```math
\bar{x} \pm 1.96 \cdot \frac{s}{\sqrt{n}}
```

The 95% is the success rate of the recipe. Draw a fresh sample every day and compute an interval from each: in the long run, 95 of every 100 intervals cover the true mean and 5 miss it. Larger samples give narrower intervals.

**Example:** A phone model is tested in 64 battery runs. The average is 8.2 hours and the standard deviation is 1.6 hours. The standard error is 1.6 / √64 = 0.2, so the interval is 8.2 ± 0.39, from 7.81 to 8.59 hours.

**Mock interview:**

**Interviewer:** 64 battery tests average 8.2 hours, with a standard deviation of 1.6. How precise is that average?

**Candidate:** The standard error is 1.6 over 8, which is 0.2 hours. A 95% interval is the mean plus or minus about 0.39, so roughly 7.8 to 8.6 hours.

**Interviewer:** Can I print "95% chance that the true average is between 7.8 and 8.6"?

**Candidate:** Strictly, no. In this framework the true average is a fixed number, and it is either in that range or not. The 95% belongs to the procedure, which covers the truth in 95% of repeated samples. A Bayesian credible interval would allow your sentence, but it needs a prior.

**Interviewer:** Marketing wants plus or minus 0.2 instead of 0.39.

**Candidate:** That is about half the width. The width falls with the square root of n, so I need about four times as many runs, around 256.

**Interviewer:** And an interval for the median?

**Candidate:** I can read one from the sorted data. Each value falls below the true median with probability one half, so the number below it follows a Binomial(n, 1/2). For 64 values, the 24th and the 41st smallest form an interval with at least 95% coverage, whatever the shape of the distribution. The bootstrap is an alternative.

**Follow-ups:**

- *"What changes with only 10 values?"* Use the t distribution instead of 1.96. For 10 values the multiplier is about 2.26, so the interval is wider. The data must also be roughly normal.

## What is the bootstrap, and when do you use it?
<!-- id: stat-bootstrap | related: stat-confidence-interval, stat-clt, dc-bootstrap, dc-permutation-test -->

The bootstrap treats your sample as if it were the population. Pick n values from it at random, putting each one back after it is picked, and calculate the statistic on this resample. Do that thousands of times. The spread of the results shows how much the statistic would vary between real samples, and their 2.5th and 97.5th percentiles make a 95% interval. The same recipe works for a median, a ratio, AUC or F1.

**Example:** Eleven support calls last 3, 4, 4, 5, 6, 7, 7, 8, 9, 11 and 60 minutes. The median is 7 minutes, and 10,000 resamples with one fixed seed give a 95% interval of 4 to 9. The mean is 11.3 minutes, with an interval of about 5.4 to 21.5. The mean is much less certain, because it depends on how many times the 60 is drawn.

**Mock interview:**

**Interviewer:** Your model has an F1 of 0.82 on the test set. How sure are you about that number?

**Candidate:** F1 has no simple standard error, so I would bootstrap it. Each round draws test examples at random, as many as the test set has, with repeats allowed, and computes F1. After maybe 10,000 rounds, the 2.5th and 97.5th percentiles give the interval.

**Interviewer:** Why allow repeats?

**Candidate:** Otherwise a resample of full size is the same dataset in another order, and the score never changes. With repeats, each round imitates drawing a fresh test set.

**Interviewer:** Now compare two models on the same test set.

**Candidate:** I resample the examples once per round and score both models on that same resample. Then I look at the interval of the difference. Pairing removes the noise from hard and easy examples.

**Interviewer:** When does the bootstrap fail?

**Candidate:** With very small samples, because they do not represent the population. For extremes such as the maximum, because a resample can never exceed the largest value seen. And with dependent rows, such as many rows per user. Then I would resample whole users.

## What is a p-value?
<!-- id: stat-p-value | related: stat-errors, stat-confidence-interval, stat-t-test, stat-ab-testing, dc-permutation-test -->

Start by assuming the null hypothesis: there is no effect. The p-value is how often, in that world, random variation alone would produce data that disagrees with the null as much as your data does, or more. If that is rare, the null looks doubtful. The usual cutoff is 0.05, set before the test. The p-value says nothing direct about how probable the null is, or how large the effect is.

**Example:** A grower tests a seed coating. Of 200 coated seeds, 172 sprout (86%). Of 200 plain seeds, 154 do (77%). A two-sided z-test gives p = 0.02. If the coating did nothing, about 2 experiments in 100 would show a gap of 9 points or more, in one direction or the other.

**Mock interview:**

**Interviewer:** 86% of the coated seeds sprouted and 77% of the plain ones, with p = 0.02. Explain the 0.02 to me.

**Candidate:** Imagine the coating is useless and you repeat this experiment many times. About 2 in 100 repeats would still show a gap of 9 points or more, just from which seeds landed in which group. That is unusual enough to doubt that the coating is useless.

**Interviewer:** Great, so we are 98% certain that it works.

**Candidate:** The number does not say that. It was computed by assuming the coating does not work, so it cannot also be the probability of that assumption. To get such a probability, I would need a prior and Bayes' theorem.

**Interviewer:** Should the grower buy it?

**Candidate:** That depends on the size of the gain. The 95% interval for the gap runs from about 1.4 to 16.6 points. At the low end, the coating may not pay for itself. I would compare the range with its price, or test more seeds.

**Interviewer:** They tried ten coatings, and this was the best one.

**Candidate:** Then I trust it less. With ten useless coatings, the chance that at least one gets below 0.05 is about 40%, if the tests are independent. A Bonferroni correction asks for 0.05 / 10 = 0.005, and 0.02 misses that. I would retest this coating on new seeds.

**Follow-ups:**

- *"What does a large p-value, such as 0.4, mean?"* The test failed to find a difference. That does not prove there is none. The sample may have been too small to see it.
- *"Can a tiny p-value go with a useless effect?"* Yes. With enough data, even a gap of 0.1 points gets a small p-value. Always show the effect with its interval.

## What are type I and type II errors, and what is power?
<!-- id: stat-errors | related: stat-p-value, stat-ab-testing, ml-precision-recall -->

A test can go wrong in two ways. The first is a false alarm, called a type I error: the null is true, but you reject it. You control its rate, α, by choosing the threshold, commonly 0.05. The second is a miss, called a type II error: there is an effect, but the test does not detect it. Its rate is β. Power is 1 - β, the chance of finding an effect that is really there.

| | Null is true | Null is false |
| --- | --- | --- |
| Reject the null | Type I error (α) | Correct (power) |
| Do not reject | Correct | Type II error (β) |

With a fixed sample size, lowering one error raises the other. More data lowers β without raising α.

**Example:** In a spam filter where the null is "this email is fine", a type I error sends a real email to spam and a type II error lets spam through.

**Mock interview:**

**Interviewer:** Explain type I and type II errors with an example.

**Candidate:** Take a fire alarm. The null is "no fire". A type I error is the alarm ringing with no fire. A type II error is a fire with no alarm.

**Interviewer:** Which is worse?

**Candidate:** It depends on the cost. For the fire alarm, a missed fire is far worse, so I accept more false alarms. For a filter that deletes email, a false alarm loses a real message, so I would be stricter.

**Interviewer:** How do you lower both?

**Candidate:** Collect more data or reduce the noise. Moving the threshold only trades one for the other.

**Interviewer:** 8% of visitors sign up. You want to detect a rise to 9%. How many visitors?

**Candidate:** With α at 0.05 and 80% power, the usual formula gives about 12,200 per group. Half the effect would need about four times as many, because the sample size grows with one over the effect squared.

## How does a t-test work, and which version do you pick?
<!-- id: stat-t-test | related: stat-p-value, stat-parametric-tests, stat-clt, dc-permutation-test -->

A t-test asks whether a difference in means is large compared with its noise. The statistic is the difference divided by its standard error. The result is compared with a t distribution, which has heavier tails than the normal because the standard deviation is estimated from the data.

| Version | Question | Example |
| --- | --- | --- |
| One-sample | Does a mean differ from a fixed value? | Is the average wait 10 minutes? |
| Two-sample | Do two separate groups differ? | Page A users against page B users |
| Paired | Did the same units change? | The same users before and after |

For two separate groups, Welch's version is the safe default, since it does not assume equal variances:

```math
t = \frac{\bar{x}_1 - \bar{x}_2}{\sqrt{s_1^2/n_1 + s_2^2/n_2}}
```

The test assumes independent observations and means that are roughly normal, either because the data is or because the sample is large.

**Example:** Task times are `[12, 14, 11, 13, 15]` for one design and `[15, 17, 14, 18, 16]` for the other. The means are 13 and 16, and both variances are 2.5. The standard error is √(0.5 + 0.5) = 1, so t = 3.0 with 8 degrees of freedom and p = 0.017.

**Mock interview:**

**Interviewer:** Five people used design A and five others used design B. The mean times are 13 and 16. Is that real?

**Candidate:** I need the spread. If both variances are 2.5, the standard error of the difference is 1, so t is 3. With 8 degrees of freedom, p is about 0.017. That is evidence of a difference, though five per group is small.

**Interviewer:** What if the same five people used both designs?

**Candidate:** Then I would use a paired test. I take the difference for each person and test whether its mean is zero. That removes the variation between people, so it usually has more power.

**Interviewer:** Why a t distribution and not a normal one?

**Candidate:** I estimate the standard deviation from the sample, which adds uncertainty. The t distribution has heavier tails to cover that. Past a few hundred observations the two are almost the same.

**Interviewer:** And with three designs?

**Candidate:** Running all pairs of t-tests raises the false positive rate. I would run an ANOVA first, or test the pairs with a correction.

## When do you pick a non-parametric test over a parametric one?
<!-- id: stat-parametric-tests | related: stat-t-test, stat-bootstrap, dc-permutation-test -->

A parametric test assumes the data, or the statistic, follows a known family such as the normal, and tests its parameters. A non-parametric test makes weaker assumptions and often works on ranks or on shuffled data. Parametric tests have a little more power when their assumptions hold. Non-parametric tests are safer for small, skewed or ordinal data.

| Parametric | Non-parametric counterpart |
| --- | --- |
| Two-sample t-test | Mann-Whitney U, permutation test |
| Paired t-test | Wilcoxon signed-rank |
| One-way ANOVA | Kruskal-Wallis |
| Pearson correlation | Spearman correlation |

**Example:** Ten users per group rate a feature from 1 to 5. The scale is ordinal and the samples are small, so Mann-Whitney fits better than a t-test.

**Follow-ups:**

- *"Does non-parametric mean no assumptions?"* No. Most still need independent observations.
- *"Does Mann-Whitney compare medians?"* Not in general. It tests whether values in one group tend to be larger. It compares medians only if the two distributions have the same shape.

## How do you design an A/B test?
<!-- id: stat-ab-testing | related: stat-p-value, stat-errors, stat-causal-inference, stat-correlation-causation -->

An A/B test splits users at random into two groups, shows each group one version and compares one metric. Random assignment makes the groups alike on average, so a difference can be credited to the change.

1. State the hypothesis and one main metric. Add guardrail metrics, such as latency.
2. Choose the smallest effect worth finding, α and power. Compute the sample size.
3. Assign users at random and keep each user in the same group.
4. Run for the planned time, in full weeks, so all weekdays are covered.
5. Check that the group sizes match the plan, then compute the effect, its interval and the p-value.

**Example:** To detect a move from 8% to 9% with α = 0.05 and 80% power, you need about 12,200 users per group.

**Mock interview:**

**Interviewer:** We want to test a new checkout button. How do you set it up?

**Candidate:** I would randomize by user and take purchase rate as the main metric. Then I agree on the smallest lift worth launching, and compute the sample size from that lift, 5% significance and 80% power.

**Interviewer:** On day three the p-value is 0.04. Do we stop?

**Candidate:** No. Checking every day and stopping at the first good value raises the false positive rate well above 5%. I would run to the planned size, or use a sequential method that is built for early looks.

**Interviewer:** The split came out 52 to 48 on a million users. We planned 50 to 50.

**Candidate:** That is a sample ratio mismatch. On a million users, chance does not explain it. Something in assignment or logging is broken, so I would find the cause before reading any metric.

**Interviewer:** When would you not randomize by user?

**Candidate:** When users affect each other, as in a social network or a marketplace. Then I would randomize by cluster, such as a city.
