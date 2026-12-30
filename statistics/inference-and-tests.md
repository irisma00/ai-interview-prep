# Inference and hypothesis tests

## What is the bootstrap, and when do you use it?
<!-- id: stat-bootstrap | related: stat-confidence-interval, stat-sample-mean, dc-bootstrap, dc-permutation-test -->

The bootstrap treats your sample as if it were the population. Pick n values from it at random, putting each one back after it is picked, and calculate the statistic on this resample. Do that thousands of times. The spread of the results shows how much the statistic would vary between real samples, and their 2.5th and 97.5th percentiles make a 95% interval. The same recipe works for a median, a ratio, AUC or F1.

**Example:** Eleven support calls last 3, 4, 4, 5, 6, 7, 7, 8, 9, 11 and 60 minutes. The median is 7 minutes, and 10,000 resamples with one fixed seed give a 95% interval of 4 to 9. The mean is 11.3 minutes, with an interval of about 5.4 to 21.5. The mean is much less certain, because it depends on how many times the 60 is drawn. With only 11 calls, read both intervals as rough.

**Mock interview:**

**Interviewer:** Your model has an F1 of 0.82 on the test set. How sure are you about that number?

**Candidate:** F1 has no simple standard error, so I would bootstrap it. Each round draws test examples at random, as many as the test set has, with repeats allowed, and computes F1. After maybe 10,000 rounds, the 2.5th and 97.5th percentiles give the interval.

**Interviewer:** Why allow repeats?

**Candidate:** Otherwise a resample of full size is the same dataset in another order, and the score never changes. With repeats, each round imitates drawing a fresh test set.

**Interviewer:** Now compare two models on the same test set.

**Candidate:** I resample the examples once per round and score both models on that same resample. Then I look at the interval of the difference. Pairing removes the noise from hard and easy examples.

**Interviewer:** When does the bootstrap fail?

**Candidate:** With very small samples, because they do not represent the population. For extremes such as the maximum, because a resample can never exceed the largest value seen. And with dependent rows, such as many rows per user. Then I would resample whole users.

## How does a t-test work, and which version do you pick?
<!-- id: stat-t-test | related: stat-p-value, stat-sample-mean, dc-permutation-test -->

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

## How large must a sample be before you can use a normal interval?
<!-- id: stat-sample-mean | related: stat-standard-error, stat-confidence-interval, stat-bootstrap, stat-heavy-tails, dc-sampling -->

There is no fixed number. The central limit theorem says that the average of many independent values with finite variance is close to normal, whatever the single values look like. How fast this happens depends on the skew. For a symmetric variable, 30 values can be plenty. For a rare event or a long tail, even hundreds may be too few. For a rate, a common check is at least 10 expected successes and 10 expected failures.

**Example:** The interval "estimate plus or minus 1.96 standard errors" should cover the true rate 95% of the time. The exact coverage:

| True rate | n = 30 | n = 100 | n = 1,000 |
| --- | --- | --- | --- |
| 2% | 45% | 87% | 95% |

For a true rate of 50%, 30 values already give 96%.

**Mock interview:**

**Interviewer:** You have 30 values. Is the mean normal?

**Candidate:** I cannot say from the 30 alone. If the values are roughly symmetric, the mean is close to normal. If this is a click rate of 2%, no: I expect less than one click.

**Interviewer:** What goes wrong then?

**Candidate:** More than half of such samples have no click at all. The interval is then zero wide and misses the true rate. In total it covers the truth 45% of the time, not 95%.

**Interviewer:** What do you use for rates like this?

**Candidate:** A Wilson interval or an exact binomial one. Both work with zero clicks.

**Interviewer:** Does the theorem say that the data becomes normal with more rows?

**Candidate:** No. The data keeps its shape. Only the distribution of the average gets closer to normal.

## Two confidence intervals overlap. Are the values the same?
<!-- id: stat-confidence-interval | related: stat-p-value, stat-standard-error, stat-bootstrap, stat-prior, dc-bootstrap -->

Not necessarily. Two 95% intervals can overlap although the difference is significant. Compute an interval for the difference itself and check if it contains 0. A 95% interval comes from a method that catches the true value in 95% of repeated samples. It is a range of values that fit the data, not a range that holds 95% of the rows.

**Example:** Version A scores 100 and version B 107, each with a standard error of 2. The intervals are 96.1 to 103.9 and 103.1 to 110.9, so they overlap. For independent samples, the difference has a standard error of √(2² + 2²) = 2.83. Its interval is 1.5 to 12.5, which excludes 0.

**Mock interview:**

**Interviewer:** The error bars of A and B overlap, so I wrote "no difference". All right?

**Candidate:** I would not write that yet. The bars describe A and B one at a time. The question is about B minus A.

**Interviewer:** The scores are 100 and 107, each with a standard error of 2.

**Candidate:** If the samples are independent, the standard error of the difference is 2.83. The interval is 7 plus or minus 5.5, so about 1.5 to 12.5. There is a difference, but its size is quite uncertain.

**Interviewer:** And if both versions ran on the same test cases?

**Candidate:** Then I use the difference per case. Easy and hard cases affect both versions, so the interval is usually narrower.

**Interviewer:** Is there a 95% chance that the true difference is between 1.5 and 12.5?

**Candidate:** Not in the strict reading. The 95% describes the method over many samples. For a probability about this one difference, I need a prior and a Bayesian interval.

## The p-value is 0.03. What may you conclude?
<!-- id: stat-p-value | related: stat-confidence-interval, stat-effect-size, stat-multiple-testing, stat-t-test, dc-permutation-test -->

If there were no effect and the test's assumptions held, a result at least this extreme would turn up 3% of the time. That is all. It is not the chance that there is no effect, and it says nothing about the size of the effect. How much you should believe the result also depends on how plausible the effect was before the test.

**Example:** A team tests 1,000 ideas, and 100 of them really work. With a cutoff of 0.05 and 80% power, it finds 80 of the 100. It also gets 45 false alarms from the other 900. So 36% of its 125 "wins" are wrong, not 5%.

**Mock interview:**

**Interviewer:** The p-value is 0.03. So the chance that our change does nothing is 3%?

**Candidate:** No. The 3% assumes that the change does nothing. It tells how rare the data would then be, not how likely that assumption is.

**Interviewer:** How would I get the number I want?

**Candidate:** I need to know how often such changes work. If 1 in 10 of your ideas works, with 80% power and a cutoff of 0.05, about 36% of all significant results are false.

**Interviewer:** That is a lot. What should we do?

**Candidate:** Repeat the important tests, use a stricter cutoff for surprising claims, and always look at the interval of the effect.

**Interviewer:** The next test gives 0.3. Is the idea dead?

**Candidate:** Not from that alone. If the interval includes gains that you would care about, the test was too small. If it includes only tiny effects, I would drop the idea.

## You test 20 metrics and one is significant. What now?
<!-- id: stat-multiple-testing | related: stat-p-value, stat-peeking, stat-sample-size, stat-unclear-result -->

One hit is what chance alone would give. With 20 independent tests at 0.05 and no real effect, you expect one false alarm, and the chance of at least one is 64%. Choose one main metric before the test. For the others, correct the cutoffs or treat them as ideas for the next test.

| Method | Controls | Rule for m tests |
| --- | --- | --- |
| Bonferroni | the chance of any false alarm | p ≤ α / m |
| Benjamini-Hochberg | the expected share of false alarms among the hits | sort the p-values, find the largest k with p(k) ≤ kα / m, call the k smallest significant |

**Example:** For six tests, the p-values are 0.001, 0.012, 0.021, 0.04, 0.3 and 0.6. Bonferroni needs 0.0083, so only the first passes. Benjamini-Hochberg compares them with 0.0083, 0.0167, 0.025, 0.0333, 0.0417 and 0.05, so the first three pass.

**Follow-ups:**

- *"Which one do you pick?"* Bonferroni if a single false claim is costly. Benjamini-Hochberg if you screen many candidates and will check them again.
- *"We only looked at 20 user groups, not 20 metrics. Same thing?"* Yes. Every group you check is another chance for a false alarm.

## When is a significant result not important?
<!-- id: stat-effect-size | related: stat-p-value, stat-confidence-interval, stat-sample-size, stat-unclear-result -->

When the effect is too small to matter. With enough data, almost any difference becomes significant. The reverse also happens: a small test can miss a large effect. Decide before the test which effect would change your decision, and compare the interval with that value.

**Example:** You need a gain of 1 point to pay for a feature.

| Users per group | Rates | p-value | 95% interval of the gain | Decision |
| --- | --- | --- | --- | --- |
| 2,000,000 | 10.00% and 10.08% | 0.008 | 0.02 to 0.14 points | real, but too small |
| 400 | 10% and 13% | 0.18 | -1.4 to 7.4 points | unclear, test more users |

**Follow-ups:**

- *"What is Cohen's d?"* The difference of two means divided by their pooled standard deviation. It has no unit, so you can compare studies that use different scales. In a product, points or euros are easier to judge.
- *"How do you show that two versions are equally good?"* Set a margin first. If the whole 90% interval lies inside plus or minus that margin, they are equivalent at the 5% level.

## How does maximum likelihood estimate a parameter?
<!-- id: stat-max-likelihood | related: stat-squared-error, stat-prior, stat-distributions, ml-loss-functions -->

Pick the parameter value under which the observed data is most probable. Write down the probability of the data as a function of the parameter, take the log so that products become sums, and find the maximum. Minimizing cross-entropy when you train a classifier is the same thing. With little data the estimate can be extreme, because it uses no other knowledge.

**Example:** Four waiting times are 2, 3, 7 and 8 minutes. For an exponential distribution with rate λ, the log-likelihood is $4 \log \lambda - 20 \lambda$. Its derivative, $4 / \lambda - 20$, is zero at λ = 0.2. That is one event per 5 minutes, which matches the mean wait.

**Follow-ups:**

- *"Is the likelihood a probability distribution over λ?"* No. It does not have to add up to 1. With a prior, Bayes' theorem turns it into one.
- *"A coin shows heads 3 times out of 3. What is the estimate?"* It is 1, which nobody believes. A prior or smoothing fixes it.
- *"What if the model family is wrong?"* You get the closest member of that family, measured by KL divergence. Check the fit before you use it.

## The test is unclear, and the team wants a yes or no. What do you say?
<!-- id: stat-unclear-result | related: stat-effect-size, stat-confidence-interval, stat-sample-size, stat-multiple-testing -->

Give them a choice, not a p-value. An unclear test still rules things out: the ends of the 95% interval show a bad and a good case that fit the data. The truth can still lie outside. Compare both with the cost of being wrong. If the bad case is cheap and easy to undo, shipping can be right. If it is expensive, wait or test more.

**Example:** A new checkout changes the number of orders by -5 to +45 a day (95% interval), and the best guess is +20. Running it costs as much as 15 orders bring in.

| Choice | At -5 | At +20 | At +45 |
| --- | --- | --- | --- |
| Ship | lose 20 a day | gain 5 a day | gain 30 a day |
| Keep the old one | 0 | 0 | 0 |

**Mock interview:**

**Interviewer:** I run the shop. Is the new checkout better, yes or no?

**Candidate:** Probably, but maybe not enough to pay for itself. It could cost you up to about 20 orders a day, or earn you about 30.

**Interviewer:** That does not help me.

**Candidate:** More testing will not settle it soon. If the best guess stays at 20, we need about 25 times the data to tell it from 15. So the cost of a mistake should decide. How hard is it to go back?

**Interviewer:** One click.

**Candidate:** Then yes, ship it, if you can live with losing up to about 20 orders a day for a while. The best guess is a small gain. Keep a small group on the old checkout, and agree now on the drop that makes us switch back. We may not notice a small loss. If that worries you, keep the old one and test a bolder change.

**Interviewer:** The analyst before you said "not significant", so I thought it did nothing.

**Candidate:** It meant that we could not tell. "No effect" would need a narrow range around zero, and this range is wide.
