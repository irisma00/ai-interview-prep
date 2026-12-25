# Bayesian and causal reasoning

## How do Bayesian and frequentist statistics differ?
<!-- id: stat-bayesian-vs-frequentist | related: stat-bayes, stat-confidence-interval, stat-p-value, stat-mcmc -->

A frequentist treats the unknown parameter as a fixed number and probability as a long-run frequency. Uncertainty comes from imagining repeated samples. A Bayesian describes the parameter itself with a probability distribution: start with a prior belief, multiply by the likelihood of the data and get a posterior.

```math
\text{posterior} \propto \text{likelihood} \times \text{prior}
```

| | Frequentist | Bayesian |
| --- | --- | --- |
| Parameter | Fixed, unknown | Has a distribution |
| Prior | Not used | Required |
| Result | Estimate, p-value, confidence interval | Posterior, credible interval |
| 95% interval means | 95% of such intervals contain the truth | 95% probability that the parameter is inside, given the model and prior |

**Example:** A coin lands heads 7 times in 10. The frequentist estimate is 0.7, and the two-sided p-value for a fair coin is 0.34, so there is no evidence of bias. A Bayesian with a flat prior gets a Beta(8, 4) posterior: mean 0.67, 95% credible interval 0.39 to 0.89, and an 89% probability that the coin favors heads.

**Mock interview:**

**Interviewer:** A coin gives 7 heads in 10 flips. How would a frequentist and a Bayesian describe it?

**Candidate:** The frequentist estimates 0.7 and asks how odd 7 of 10 is for a fair coin. The p-value is 0.34, so there is no evidence against fairness. The Bayesian starts with a prior, say flat, and gets a posterior with mean 0.67. From it I can say there is an 89% probability the coin favors heads.

**Interviewer:** Those sound like opposite conclusions.

**Candidate:** They answer different questions. The first is how surprising the data is if the coin is fair. The second is how plausible each bias is. With a flat prior, I also said that a fair coin is nothing special. For a real coin, I would use a prior centered tightly on 0.5, and the posterior would barely move.

**Interviewer:** Isn't the prior just a way to get the answer you want?

**Candidate:** It can be abused, so I would state it and show the result under a few priors. With plenty of data the prior matters little.

**Interviewer:** When would you choose Bayesian methods?

**Candidate:** With little data and real prior knowledge, with many small groups that should share information, or when a decision needs a direct probability. For a standard large A/B test, the frequentist route is simple and well understood.

## What is Markov chain Monte Carlo?
<!-- id: stat-mcmc | related: stat-bayesian-vs-frequentist, stat-random-numbers -->

MCMC draws samples from a distribution you can score but cannot sample directly. It is mostly used for Bayesian posteriors, where the normalizing constant is too hard to compute. It builds a random walk whose long-run visits match the target distribution. Then any quantity, such as a mean or an interval, is computed from the samples.

The Metropolis algorithm is the simplest version, for a symmetric proposal:

1. From the current point, propose a random nearby point.
2. If the target density is higher there, move.
3. If it is lower, move with probability equal to the ratio of the two densities. Otherwise stay and count the current point again.

Only the ratio is needed, so the unknown constant cancels.

**Example:** The posterior for a coin with 7 heads in 10 flips and a flat prior is proportional to p⁷(1 - p)³. A Metropolis run of 100,000 steps on that expression gives a mean of about 0.667. The exact answer is 8 / 12 = 0.667.

**Follow-ups:**

- *"What is burn-in?"* The first samples depend on the starting point, so they are thrown away.
- *"How do you know it converged?"* Run several chains from different starts and compare them. The R-hat statistic should be close to 1. Also check the effective sample size, because neighboring samples are correlated.
- *"What is used in practice?"* Hamiltonian Monte Carlo and its NUTS variant, in tools such as Stan and PyMC. They use gradients and take longer, better steps.

## Why is correlation not causation?
<!-- id: stat-correlation-causation | related: stat-causal-inference, stat-ab-testing, stat-covariance -->

Two variables are correlated when knowing one helps to predict the other along a line. That can happen without any effect between them. Among children, shoe size goes with reading skill, because age raises both. A cause means more: if you changed one variable yourself, the other would change. The most convincing evidence comes from an experiment where chance decides who gets the treatment.

The reverse trap exists too. A correlation near 0 does not rule out a strong link. Energy use is high on very cold and very hot days, so its correlation with temperature can be close to 0 over a year.

**Example:** People who own a running watch run more each week than people who do not. The watch may motivate them. But keen runners are also the ones who buy such watches. To separate the two, hand out watches by lottery and compare the winners with the losers.

**Mock interview:**

**Interviewer:** Employees with a fitness watch walk 2,000 more steps a day. Should the company buy one for everybody?

**Candidate:** The gap alone does not support that. People who like to move are more likely to buy a watch, so motivation could explain all of it. It is a confounder: it affects both owning a watch and walking.

**Interviewer:** What evidence would convince you?

**Candidate:** A lottery. Offer watches to a random half of the volunteers and measure everyone's steps the same way, for example with their phones. Chance spreads motivated people over both halves, so a remaining gap comes from the watch.

**Interviewer:** The watches are already ordered, and offices get them in different months.

**Candidate:** That helps. I can compare how steps change in the offices that got watches with the change in offices still waiting. It assumes that both would have followed the same trend, so I would check that they did in the months before.

**Interviewer:** Suppose motivation is not the reason. What else could create the gap?

**Candidate:** The direction could be reversed: someone starts walking more and then buys a watch to track it. The data could be selected: people who stopped wearing their watch may be missing. Or it could be noise, if someone compared dozens of gadgets and showed me the best one.

**Follow-ups:**

- *"Pearson or Spearman?"* Pearson asks how close the points are to a line. Spearman applies the same formula to ranks, so any relationship that never changes direction scores high, and outliers matter less. For x from 1 to 10 and y = x³, Pearson is 0.93 and Spearman is exactly 1.

## What is causal inference?
<!-- id: stat-causal-inference | related: stat-correlation-causation, stat-ab-testing, stat-sem -->

Causal inference estimates what an action changes. For each unit there are two possible outcomes, with and without the action, and only one is ever seen. The work is to find a fair stand-in for the missing one.

| Method | Idea | Main assumption |
| --- | --- | --- |
| Randomized experiment | Chance decides who is treated | Units do not affect each other |
| Regression or matching | Compare units with the same confounders | All confounders are measured |
| Difference-in-differences | Compare changes over time in two groups | Trends would have been parallel |
| Instrumental variable | Use an outside push that affects only the treatment | The push affects the outcome only through the treatment |
| Regression discontinuity | Compare units just above and below a cutoff | Units cannot fine-tune their side of the cutoff |

**Example:** A free shipping rule starts at 50 dollars. Customers just above and just below that amount are alike, so comparing their return rate estimates the effect of free shipping near the cutoff. If customers add small items to reach 50 dollars, the comparison breaks.

**Follow-ups:**

- *"Should you control for every variable you have?"* No. Controlling for something the treatment changes hides part of the effect. Controlling for a common result of treatment and outcome (a collider) creates a false link.
- *"What is Simpson's paradox?"* A trend in every group that reverses when the groups are pooled, because the group sizes differ. The causal story tells you which view is right.

## What is structural equation modeling?
<!-- id: stat-sem | related: stat-causal-inference, stat-linear-regression -->

Structural equation modeling (SEM) fits several linked regression equations at once. It has two parts. A measurement model ties hidden concepts, such as satisfaction, to the items that measure them. A structural model describes how those concepts affect each other. The fit is judged by how well the model reproduces the observed covariances.

**Example:** Three survey items measure "ease of use" and three measure "satisfaction". An SEM estimates how well each item reflects its concept, and how strongly ease of use predicts satisfaction, with measurement noise taken into account.

**Follow-ups:**

- *"Does a good fit prove the arrows are causal?"* No. Different arrow directions can fit the same data equally well. The direction comes from theory or design.
- *"How does it differ from ordinary regression?"* A variable can be an outcome in one equation and an input in another, and concepts can be hidden. Ordinary regression has one outcome and treats inputs as measured without error.
