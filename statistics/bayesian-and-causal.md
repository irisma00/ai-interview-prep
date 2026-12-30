# Bayesian and causal reasoning

## Why is correlation not causation?
<!-- id: stat-correlation-causation | related: stat-diff-in-diff, stat-sample-size, stat-covariance -->

Two variables are correlated when knowing one helps to predict the other along a line. That can happen without any effect between them. Among children, shoe size goes with reading skill, because age raises both. A cause means more: if you changed one variable yourself, the other would change. The most convincing evidence comes from an experiment where chance decides who gets the treatment.

The reverse trap exists too. A correlation near 0 does not rule out a strong link. Energy use is high on very cold and very hot days, so its correlation with temperature can be close to 0 over a year.

**Example:** People who own a running watch run more each week than people who do not. The watch may motivate them. But keen runners are also the ones who buy such watches. To separate the two, hand out watches by lottery and compare the winners with the losers.

**Mock interview:**

**Interviewer:** Employees with a fitness watch walk 2,000 more steps a day. Should the company buy one for everybody?

**Candidate:** The gap alone does not support that. People who like to move are more likely to buy a watch, so motivation could explain all of it. It is a confounder: it affects both owning a watch and walking.

**Interviewer:** What evidence would convince you?

**Candidate:** A lottery. Offer watches to a random half of the volunteers and measure everyone's steps the same way, for example with their phones. Chance spreads motivated people over both halves, so a gap larger than chance would produce comes from the watch.

**Interviewer:** The watches are already ordered, and offices get them in different months.

**Candidate:** That helps. I can compare how steps change in the offices that got watches with the change in offices still waiting. It assumes that both would have followed the same trend, so I would check that they did in the months before.

**Interviewer:** Suppose motivation is not the reason. What else could create the gap?

**Candidate:** The direction could be reversed: someone starts walking more and then buys a watch to track it. The data could be selected: people who stopped wearing their watch may be missing. Or it could be noise, if someone compared dozens of gadgets and showed me the best one.

**Follow-ups:**

- *"Pearson or Spearman?"* Pearson asks how close the points are to a line. Spearman applies the same formula to ranks, so any relationship that never changes direction scores close to 1 or -1, and outliers matter less. For x from 1 to 10 and y = x³, Pearson is 0.93 and Spearman is exactly 1.

## How much does a prior change the answer?
<!-- id: stat-prior | related: stat-bayes, stat-max-likelihood, stat-confidence-interval, stat-rule-of-three -->

A lot with little data, and hardly at all with much data. A prior acts like extra data that you had before. For a rate, a Beta(a, b) prior counts as a successes and b failures. After k successes in n trials, the mean estimate is $(a + k) / (a + b + n)$.

**Example:** Past campaigns had a click rate near 5%, which you write as Beta(2, 38), worth 40 views. A new campaign has 3 clicks in 20 views.

| Data | Raw rate | With the prior |
| --- | --- | --- |
| 3 of 20 | 15% | 5 / 60 = 8.3% |
| 300 of 2,000 | 15% | 302 / 2,040 = 14.8% |

**Mock interview:**

**Interviewer:** A new campaign has 3 clicks in 20 views. Is it three times better than the usual 5%?

**Candidate:** I doubt it. With 20 views, one click more or less moves the rate by 5 points. Using our past campaigns as a prior, I estimate about 8%.

**Interviewer:** Where do the 40 extra views come from?

**Candidate:** From how much past campaigns differed. If they were all close to 5%, the prior should count for more views. If they varied widely, for fewer.

**Interviewer:** Isn't that subjective?

**Candidate:** It is an assumption that I can show and test. I would repeat the result with a weaker and a stronger prior. If the decision changes, the data is too thin to decide.

**Interviewer:** When would you skip the prior?

**Candidate:** With 2,000 views it moves the rate by 0.2 points, so it no longer matters.

## Which variables should you not control for?
<!-- id: stat-bad-controls | related: stat-correlation-causation, stat-simpson, stat-selection-bias, stat-correlated-features -->

Do not control for anything that the treatment changes, or for a common result of the treatment and the outcome. Control for causes that both share. More controls are not always safer.

| Role | Picture | Control? |
| --- | --- | --- |
| Confounder | treatment ← Z → outcome | yes |
| Mediator | treatment → Z → outcome | no, if you want the total effect |
| Collider | treatment → Z ← outcome | no, it creates a false link |

**Example:** A company hires people if skill plus charm is high enough. In a simulation with normal scores, the two are unrelated among all applicants. Among the 14% who are hired, their correlation is -0.68. The hiring rule is the collider: a hired person with little charm must have a lot of skill.

**Follow-ups:**

- *"You want the effect of training on pay. Do you control for the job title?"* Not for the total effect. Training may raise pay through a better title, and the control removes that part.
- *"How do you decide which role a variable has?"* From knowledge of how the data came about, drawn as a graph. The correlations alone cannot tell.

## When can you trust a difference in differences?
<!-- id: stat-diff-in-diff | related: stat-cutoff, stat-interference, stat-regression-to-mean, stat-correlation-causation -->

When the two groups would have moved in parallel without the change. You compare how much each group changed, so a fixed gap between them does no harm. A gap that was already growing does. You cannot prove the assumption, but you can look at the time before the change: the gap should be steady there.

**Example:** Store A gets a new layout before month 4. Store B does not. The table shows average sales per day.

| Month | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Store A | 18 | 19 | 20 | 26 |
| Store B | 16 | 17 | 18 | 21 |
| Gap | 2 | 2 | 2 | 5 |

The estimate is (26 - 20) - (21 - 18) = 3. Now suppose store A had sold 14, 17 and 20 before. The estimate is still 3, but the gap was already growing by 2 a month: -2, 0, 2. Only 1 of the 3 is more than that trend.

**Follow-ups:**

- *"How sure can you be with two stores?"* Not very. Anything that happens to only one store in month 4 looks like the effect. More stores in both groups help. If store A takes customers from store B, the estimate is also too high.
- *"Store A was chosen because month 3 was bad. Does it matter?"* Yes. A bad month tends to be followed by a better one, so the estimate is too high.
- *"Does the scale matter?"* Yes. Two groups that start at different levels and both grow by 10% are parallel in logs, but not in sales.

## A reward starts at 100 points. How do you measure its effect?
<!-- id: stat-cutoff | related: stat-diff-in-diff, stat-bad-controls, stat-selection-bias, stat-correlation-causation -->

Compare people just above the limit with people just below it. They are almost the same, except for the reward. Fit a line on each side near the limit: the jump at the limit is the effect. This is a regression discontinuity. It works if people cannot place themselves exactly on one side, and if nothing else changes at the same limit.

**Example:** Customers with 100 points or more get free shipping. Near the limit, the line from below reaches 8 orders a year at 100 points, and the line from above starts at 10. The effect is 2 orders a year. All customers with free shipping average 15 orders and all others 5, but that gap of 10 mixes the effect with who they are. Count only orders placed after the points were checked.

**Mock interview:**

**Interviewer:** Customers with free shipping order three times as often. Does free shipping cause that?

**Candidate:** Probably not all of it. Customers get it by collecting points, so they were active before. I would compare those just above 100 points with those just below.

**Interviewer:** What could break that?

**Candidate:** Customers who know the rule may buy something small to reach 100. I would check for a jump in the number of customers right at the limit.

**Interviewer:** You find an effect of 2 orders a year. Does it hold for everyone?

**Candidate:** Not necessarily. I measured it only for customers near 100 points. For new customers it may be very different.

**Interviewer:** How near is near?

**Candidate:** It is a trade. A narrow window is fairer, but has fewer people. I would show the result for several widths. If it changes a lot with the width, I do not trust it.
