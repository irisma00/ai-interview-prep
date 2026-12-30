# Experiments

## How many users does an A/B test need?
<!-- id: stat-sample-size | related: stat-effect-size, stat-peeking, stat-variance-reduction, stat-t-test, dc-sample-size -->

It depends on four things: the base rate or the noise, the smallest effect worth finding, the false alarm rate α, and the power, which is the chance to detect that effect if it exists. For two rates, each group needs about

$$n = \frac{(z_{1-\alpha/2} + z_{\text{power}})^2 \, [p_1(1-p_1) + p_2(1-p_2)]}{(p_2 - p_1)^2}$$

With α = 0.05 and 80% power, the first factor is 7.85. The effect is squared, so an effect half as large needs about four times the users.

**Example:** The base rate is 5%.

| Rate to detect | Users per group |
| --- | --- |
| 6% | 8,155 |
| 5.5% | 31,231 |
| 5.25% | 122,121 |

**Mock interview:**

**Interviewer:** 5% of visitors sign up. How long should we test a new form?

**Candidate:** I need two more facts: the smallest gain that would make you ship it, and the visitors per day.

**Interviewer:** Half a point, and 10,000 visitors a day.

**Candidate:** That takes about 31,000 per group, so 62,000 in total. It is a bit more than 6 days. I would run it for two full weeks, because weekends may differ and a new form can get extra attention at first.

**Interviewer:** We only have 1,000 a day.

**Candidate:** Then it takes 62 days. I would look for a larger change, a metric with less noise, or a step earlier in the funnel that more people reach.

**Interviewer:** Why 80% power?

**Candidate:** It is a habit, not a law. It means missing one in five real effects of that size. For 90%, we need about 42,000 per group.

## Why not stop a test as soon as it is significant?
<!-- id: stat-peeking | related: stat-multiple-testing, stat-sample-size, stat-p-value -->

Each look is another chance for a false alarm. A p-value below 0.05 at some moment is much more likely than at one fixed moment. Fix the sample size and look once, or use a method made for repeated looks: group sequential bounds, or always-valid p-values.

**Example:** In a simulation of 20,000 tests with no effect, one look at the end gives 5% false alarms. Looking 10 times at equal steps and stopping at the first p-value below 0.05 gives 19%.

**Mock interview:**

**Interviewer:** The dashboard shows p = 0.04 on day 3 of 14. Can we ship?

**Candidate:** Was day 3 planned as a look?

**Interviewer:** No, someone checks it every day.

**Candidate:** Then 0.04 is weak evidence. If we stop at the first good day, the false alarm rate is far above 5%. With 14 daily looks it is about 22%. The effect is also likely to be overstated, because we stop on a lucky high.

**Interviewer:** But waiting costs money if the change is good.

**Candidate:** Then I would plan early looks for the next test. With an O'Brien-Fleming bound, early looks need very strong evidence, and the final look keeps almost the full 0.05.

**Interviewer:** What if the test clearly hurts users on day 3?

**Candidate:** I stop it. Protecting users is a different decision, so I set a limit for harm before the test starts.

## An A/B test has 50,600 users in one group and 49,400 in the other. Is that a problem?
<!-- id: stat-sample-ratio | related: stat-selection-bias, stat-sample-size, stat-interference -->

Yes, if the plan was an even split. The gap looks small, but chance almost never makes one this large. The standard deviation of the difference is √100,000 = 316, so 1,200 is 3.8 of them, with p = 0.00015. Something removes or adds users in one group, and those users may differ from the rest. Do not read the results before you find the cause.

**Example:** With 50,100 and 49,900 users, the gap is 0.6 standard deviations, with p = 0.53. That is normal.

**Follow-ups:**

- *"What are common causes?"* One version crashes before it is logged, a redirect loses slow users, a bot filter reacts to one version, or users are assigned at one point and counted at another.
- *"Can you drop users at random until the groups are equal?"* No. That repairs the count, not the bias. The missing users are still missing.
- *"Where do you look first?"* Split the ratio by browser, country and day. If it is off in one place only, the bug is there.

## One user makes many requests. How do you compute the error?
<!-- id: stat-clustered-data | related: stat-variance-of-sum, stat-standard-error, stat-bootstrap, stat-overdispersion, stat-autocorrelation -->

Count users, not requests. Requests of one user are alike, so they carry less information than the same number of independent ones. A formula that treats them as independent gives a standard error that is too small, and too many false alarms. If you assign users to groups at random, analyze by user: average per user, resample whole users in a bootstrap, or use cluster-robust standard errors.

**Example:** 1,000 users make 20 requests each. The correlation between two requests of one user is 0.2. The variance is 1 + 19 × 0.2 = 4.8 times what the simple formula says. The 20,000 requests are worth about 4,200 independent ones, and the true standard error is 2.2 times as large.

**Follow-ups:**

- *"The metric is clicks per view, and users have different numbers of views. What then?"* It is a ratio of two averages. Use the delta method, or a bootstrap over users.
- *"Does this matter for model evaluation?"* Yes. Ten questions about one document are a cluster. Resample documents, not questions.

## How do you make a test more sensitive without more users?
<!-- id: stat-variance-reduction | related: stat-sample-size, stat-effect-size, stat-heavy-tails, stat-clustered-data -->

Remove noise that has nothing to do with the treatment. The best source is each user's own behavior before the test. CUPED subtracts the part of the metric that the earlier value predicts:

$$Y' = Y - \theta (X - \bar{X}), \quad \theta = \mathrm{Cov}(X, Y) / \mathrm{Var}(X)$$

The variance falls to $1 - \rho^2$ of its old value, where ρ is the correlation between before and after. The expected effect stays the same, because the random split makes X equal in both groups on average.

**Example:** Spending before and during the test correlates at 0.7. The variance falls to 51%, so the test needs about half the users.

**Follow-ups:**

- *"May X come from the time of the test?"* No. The treatment may have changed it, and then you subtract part of the effect.
- *"What about new users without a history?"* CUPED does not help them. Use what you know at the start, such as country or device.
- *"What else helps?"* Count only users who could see the change, cap extreme values, or choose a metric with less noise.

## What if treated users affect the control group?
<!-- id: stat-interference | related: stat-diff-in-diff, stat-clustered-data, stat-sample-ratio -->

Then the control group no longer shows what happens without the change, and the simple comparison is biased. This is interference. It happens in social networks, in marketplaces with limited supply, and in systems that share a cache or a budget. Randomize larger units that barely touch each other, such as cities, groups of friends or time slots.

**Example:** A taxi app gives half of its riders a discount. They order more and take cars away from the others. Treated riders go up and control riders go down, so the gap overstates the gain. If the number of cars is fixed, the total number of trips may not change at all.

**Mock interview:**

**Interviewer:** We gave half of the riders in one city a discount, and their trips rose by 10% compared with the rest. What will a full launch bring?

**Candidate:** Probably less than 10%. Both groups share the same drivers. Some of the extra trips may have been taken from the control group.

**Interviewer:** How would you test it?

**Candidate:** I would switch the whole city between discount and no discount, in random time slots. Everyone in a slot then gets the same treatment.

**Interviewer:** What can go wrong with that?

**Candidate:** Effects can carry over from one slot to the next, so I use slots of a few hours and leave out the start of each one. The number of slots is also my sample size, not the number of trips.

**Interviewer:** Why not compare two cities?

**Candidate:** With two cities, any other difference between them looks like the effect. I would need many cities.
