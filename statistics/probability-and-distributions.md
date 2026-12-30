# Probability and distributions

## How do you compute the probability of combined events?
<!-- id: stat-combining-probabilities | related: stat-uncorrelated, stat-bayes, stat-expected-value -->

- **Both happen:** multiply, P(A and B) = P(A) × P(B | A). If the events are independent, the second factor is just P(B).
- **Either happens:** add, then subtract the part counted twice, P(A or B) = P(A) + P(B) - P(A and B).
- **At least one of many:** find the chance that none happens and subtract it from 1.

**Example:** On a given day it rains with probability 0.3, and independently your train is late with probability 0.4. Both: 0.3 × 0.4 = 0.12. Either: 0.3 + 0.4 - 0.12 = 0.58. If you run 3 disks and each fails within a year with probability 0.04, independently, the chance of losing at least one is 1 - 0.96³ = 0.115.

**Mock interview:**

**Interviewer:** You ship 20 devices. Each one is faulty with probability 3%. How likely is it that some customer gets a faulty one?

**Candidate:** I go through the complement. All 20 work with probability 0.97 to the power 20, about 0.544. So at least one is faulty with probability of about 0.456. I am assuming the faults are independent.

**Interviewer:** Isn't it simply 20 times 3%, so 60%?

**Candidate:** That sum is the expected number of faulty devices, 0.6, not a probability. It counts shipments with two faults twice. For 40 devices it would give 1.2, which no probability can be.

**Interviewer:** Now say the devices come from the same batch.

**Candidate:** Then independence is doubtful, since one bad part could affect all of them. I need conditional probabilities. A small case: a drawer has 10 socks, 4 of them red. Drawing two red ones is 4/10 times 3/9, about 0.133, because the first draw leaves fewer red socks.

**Interviewer:** Two events can never happen together. Does that make them independent?

**Candidate:** The opposite, as long as both are possible. Their joint probability is 0, while independence would require the product of two positive numbers. Seeing one rules out the other.

## How do you use Bayes' theorem?
<!-- id: stat-bayes | related: stat-uncorrelated, stat-prior, ml-precision-recall -->

A conditional probability P(A | B) looks only at the cases where B happened and asks in what share of them A happened too. Bayes' theorem links the two directions, P(A | B) and P(B | A). That matters because data often gives you one direction, such as how often a detector fires on a real defect, while the decision needs the other: how likely a defect is once the detector fires.

```math
P(A \mid B) = \frac{P(B \mid A)\,P(A)}{P(B)}
```

P(A) is the prior, the belief before the evidence. P(A | B) is the posterior, the belief after it.

**Example:** In a factory, 2% of metal parts are cracked. A scanner flags 90% of the cracked parts and 8% of the sound ones. In a batch of 5,000:

| | Flagged | Not flagged | Total |
| --- | --- | --- | --- |
| Cracked | 90 | 10 | 100 |
| Sound | 392 | 4,508 | 4,900 |
| Total | 482 | 4,518 | 5,000 |

P(cracked | flagged) = 90 / 482 = 0.187. Fewer than one flagged part in five is really cracked.

**Mock interview:**

**Interviewer:** 2% of our parts are cracked. The scanner catches 90% of them and wrongly flags 8% of the good ones. It flags a part. Do we throw it away?

**Candidate:** Not yet. Take 5,000 parts. 100 are cracked and 90 of those get flagged. 4,900 are fine, but 8% of them, 392, get flagged as well. That makes 482 flags with 90 real cracks, about 19%. Most of the parts we threw away would be good.

**Interviewer:** The scanner is right 90% of the time on cracks. How can the answer be 19%?

**Candidate:** The 90% is about cracked parts, and there are few of them. A small error rate on a huge group of sound parts yields more flags than a high hit rate on a tiny group. A classifier with recall of 0.90 and precision of 0.19 is the same story.

**Interviewer:** We scan flagged parts again. It flags the part a second time.

**Candidate:** I update from 19%, not from 2%. The odds were 90 to 392. Another flag multiplies them by 0.90 over 0.08, which gives about 2.6 to 1, or 72%. That holds only if the two scans make independent errors.

**Interviewer:** Do they?

**Candidate:** Probably not with the same scanner. A harmless scratch that looked like a crack will look like one again. I would use a different method for the second check, such as ultrasound.

**Follow-ups:**

- *"How would you verify the 19% in code?"* Draw parts at random with a 2% crack rate, flag each one with probability 0.90 or 0.08, and divide the cracked flagged parts by all flagged parts.
- *"What if you do not know the prior?"* Try a range. At a crack rate of 10%, the same flag would mean 56%.

## How do you compute an expected value?
<!-- id: stat-expected-value | related: stat-distributions, stat-combining-probabilities, stat-standard-error -->

The expected value is a weighted average of the outcomes, with the probabilities as weights. If you repeat the random process many times, the average result settles near it. A useful property is that expectations add up without any condition: E[X + Y] = E[X] + E[Y], also for dependent X and Y.

```math
E[X] = \sum_x x \, P(X = x)
```

**Example:** A printer jams 0 times a day with probability 0.6, once with probability 0.3 and twice with probability 0.1. The expected number of jams is 0 × 0.6 + 1 × 0.3 + 2 × 0.1 = 0.5 per day, so about 10 in 20 working days.

**Mock interview:**

**Interviewer:** A store offers a warranty for 30 dollars. A repair costs 200 dollars and one device in ten needs one. Do you buy it?

**Candidate:** The warranty saves me 0.1 times 200, so 20 dollars on average, and costs 30. On average I lose 10 dollars, so I would skip it.

**Interviewer:** Then why does anyone buy it?

**Candidate:** The average ignores risk. Someone who cannot cover a sudden 200 dollar bill may accept a small average loss to avoid it. The expected value is one input to the decision, not the whole decision.

**Interviewer:** You say 20 dollars on average, but no repair costs 20 dollars.

**Candidate:** Right. A single device costs 0 or 200. The 20 describes the mean over many devices, and it does not have to be a possible outcome.

**Interviewer:** Each call to a busy office gets through with probability 0.2. How many calls do you expect to make?

**Candidate:** Five, if the calls are independent. The first call always happens, and with probability 0.8 I am back at the start. So E equals 1 plus 0.8 E, and E is 5. In general it is 1 over p.

**Interviewer:** Ten people pick up coats at random. How many get their own?

**Candidate:** One, on average. Each person has a 1 in 10 chance, and ten such chances sum to 1. The picks affect each other, but adding expectations is still allowed. Variances are different: there I would need the covariances too.

**Follow-ups:**

- *"How would you check the coat answer?"* Shuffle the numbers 0 to 9 many times, count how many land in their own position, and average the counts. Give a standard error with the average.

## Which distributions come up most, and what does each one model?
<!-- id: stat-distributions | related: stat-sample-mean, stat-rule-of-three, stat-overdispersion, stat-expected-value -->

Pick the distribution from the way the data arises. These six come up most:

| If the quantity is | Use | Mean | Variance |
| --- | --- | --- | --- |
| The outcome of one try, 0 or 1 | Bernoulli(p) | p | p(1 - p) |
| How many of n separate tries succeed | Binomial(n, p) | np | np(1 - p) |
| How often something happens per hour, page or km | Poisson(λ) | λ | λ |
| The gap between two such events | Exponential(λ) | 1 / λ | 1 / λ² |
| A number between a and b with no favored region | Uniform(a, b) | (a + b) / 2 | (b - a)² / 12 |
| The combined effect of many small causes | Normal(μ, σ) | μ | σ² |

The first three count things, so they are discrete. The last three, in this form, are continuous.

**Example:** For a help desk: whether one ticket is urgent is Bernoulli, how many of 50 tickets are urgent is binomial, how many tickets arrive in an hour is Poisson, and the wait until the next ticket is exponential.

**Mock interview:**

**Interviewer:** Requests hit a server at random. Which distributions would you use?

**Candidate:** Poisson for the number of requests per minute, and exponential for the time between requests. They describe the same process. If the rate is 4 per minute, the average gap is a quarter of a minute.

**Interviewer:** What does the Poisson assume?

**Candidate:** Events are independent and the rate is constant. Real traffic breaks both: it has daily peaks and bursts. A quick check is that a Poisson has variance equal to its mean. If the variance is much larger, the model does not fit.

**Interviewer:** What would you use then?

**Candidate:** A negative binomial, which has an extra parameter for the spread. Or I would let the rate depend on the hour.

**Interviewer:** How is the binomial linked to the others?

**Candidate:** It is a sum of independent Bernoulli trials. When n is large and p is not close to 0 or 1, its shape approaches the normal curve. When n is large and p is tiny, a Poisson with λ equal to n times p is a good stand-in.

## How does a computer make random numbers?
<!-- id: stat-random-numbers | related: stat-distributions, stat-bootstrap, stat-prior -->

Most code uses a pseudo-random number generator. It is a fixed formula that keeps an internal state, updates it on every call and returns a number computed from it. The output passes statistical tests for randomness, but it is fully determined by the starting value, the seed. The same seed gives the same sequence, which makes experiments repeatable.

**Example:** A linear congruential generator is the simplest kind. With the rule `x = (5 * x + 3) % 16` and seed 7, the output is 6, 1, 8, 11, 10, 5, 12, 15, 14, 9, 0, 3, 2, 13, 4, 7, and then it repeats. Real generators have a far longer cycle: Python's `random` module uses the Mersenne Twister, with period 2¹⁹⁹³⁷ - 1.

**Follow-ups:**

- *"How do you get a normal or exponential value from a uniform one?"* Inverse transform sampling: feed a uniform value u in [0, 1) through the inverse CDF. For the exponential that is -ln(1 - u) / λ. For the normal, the Box-Muller method turns two uniforms into two normals.
- *"Can you use this for passwords or tokens?"* No. The Mersenne Twister can be predicted after enough outputs. Use a cryptographic source, such as Python's `secrets` module.
- *"Is one seed enough to trust a result?"* It makes a run repeatable, not reliable. Run several seeds and report the spread.

## Can two variables be uncorrelated but dependent?
<!-- id: stat-uncorrelated | related: stat-covariance, stat-variance-of-sum, stat-bayes, dc-pearson -->

Yes. Correlation measures only how well a straight line fits. Two variables are independent if knowing one never changes the distribution of the other. Independence implies zero correlation when the variances are finite, but not the other way around. If the two variables are jointly normal, zero correlation does imply independence.

**Example:** X is -2, -1, 0, 1 or 2 with equal chance, and Y is X squared. The correlation is 0, because the left half falls as much as the right half rises. Yet X fixes Y completely.

**Follow-ups:**

- *"How do you find such a link?"* Plot the pair first. Mutual information and distance correlation also react to curved links.
- *"Is it enough that both variables are normal?"* No. Take a normal X and flip its sign with a coin. Both are normal and uncorrelated, but always have the same size. The pair must be jointly normal.

## What is the variance of a sum or an average?
<!-- id: stat-variance-of-sum | related: stat-covariance, stat-standard-error, stat-expected-value, stat-clustered-data -->

Means always add. Variances add only if the variables are uncorrelated. Otherwise every pair adds twice its covariance:

$$\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\,\mathrm{Cov}(X, Y)$$

This explains why averaging helps. The average of n uncorrelated values has a variance of $\sigma^2 / n$. If every pair has correlation ρ, the variance never falls below $\rho\sigma^2$, however many values you add.

**Example:** Four models each make errors with a standard deviation of 3. If the errors are uncorrelated, their average has a standard deviation of 1.5. With a correlation of 0.5 between each pair it is 2.37, and even endless models cannot get below 2.12.

**Mock interview:**

**Interviewer:** Four models each have an error with a standard deviation of 3. What do you gain by averaging them?

**Candidate:** With uncorrelated errors, the variance falls from 9 to 9 / 4, so the standard deviation is 1.5.

**Interviewer:** They were trained on the same data.

**Candidate:** Then their errors are probably correlated. At a correlation of 0.5 the variance is 9 / 4 times (1 + 3 times 0.5), which is 5.6. The standard deviation is 2.37.

**Interviewer:** Would 100 such models solve it?

**Candidate:** No. The variance approaches 0.5 times 9, so the standard deviation stays above 2.12. I would rather add models that make different mistakes, for example with other features. Random forests do this by giving each split a random set of features.

**Interviewer:** What if two errors are negatively correlated?

**Candidate:** Then they cancel in part, and the average does better than in the uncorrelated case.

## No failures in 300 runs: how high can the failure rate be?
<!-- id: stat-rule-of-three | related: stat-confidence-interval, stat-distributions, stat-prior, agent-reliability -->

Zero failures do not mean a rate of zero. With n clean independent runs, the 95% upper limit for the rate is about 3 / n. It comes from asking which rate p would give a clean series only 5% of the time: $(1 - p)^n = 0.05$. The usual interval, the estimate plus or minus two standard errors, fails here, because it has a width of zero.

**Example:** After 300 clean runs the limit is 3 / 300 = 1%. A system that fails once in 200 runs would still pass all 300 with a chance of 22%.

**Mock interview:**

**Interviewer:** Our agent finished 300 test tasks without an unsafe action. Can we say it is safe?

**Candidate:** We can say, with 95% confidence, that the rate of unsafe actions is below 1%, for tasks like these. That is the rule of three: 3 divided by 300.

**Interviewer:** How many tasks for a limit of 0.1%?

**Candidate:** About 3,000 clean ones.

**Interviewer:** One of the 3,000 fails. What then?

**Candidate:** The rule no longer applies. An exact binomial interval still works, and I would look at that failure closely, because its cause may matter more than the rate.

**Interviewer:** Are you happy with the 3,000 as evidence?

**Candidate:** Only if they are independent and look like real use. If they are 30 tasks repeated 100 times, I learned about 30 tasks. And attackers choose rare inputs on purpose, so I would test those separately.

## What if counts vary more than a Poisson model allows?
<!-- id: stat-overdispersion | related: stat-distributions, stat-clustered-data, dc-distributions -->

A Poisson model has one number for two jobs: its variance equals its mean. Real counts often vary more, because the rate changes over time or events come in bursts. This is overdispersion. If you ignore it, standard errors are too small, and alarms go off too often. Compare the variance with the mean first. Then add the cause to the model, use a negative binomial, or scale the standard errors.

**Example:** Ten hours bring 0, 1, 0, 2, 14, 0, 1, 12, 0 and 10 support calls. The mean is 4, but the variance is 31.8, almost 8 times as large. A Poisson model with a mean of 4 gives 12 or more calls a chance of about 1 in 1,100. It happened twice in ten hours.

**Follow-ups:**

- *"How much too small are the standard errors?"* By the root of the ratio. Here that is √7.9, so a factor of about 2.8.
- *"What if there are only too many zeros?"* Some hours may be unable to have calls, such as when the line is closed. Remove those hours, or use a model with a separate part for zeros.

## Why is the average wait for a bus longer than half the average gap?
<!-- id: stat-waiting-time | related: stat-expected-value, stat-selection-bias, stat-distributions -->

You are more likely to arrive in a long gap than in a short one, because it covers more time. So the gap you land in is longer than the average gap. This is the inspection paradox. The mean wait is $E[G^2] / (2E[G])$ for a gap G. It equals half the mean gap only if all gaps are the same.

**Example:** Buses leave gaps of 2 and 18 minutes in turn. The average gap is 10 minutes. But 90% of the time falls into a long gap, where you wait 9 minutes on average. In total: 0.1 × 1 + 0.9 × 9 = 8.2 minutes, not 5.

**Follow-ups:**

- *"What if the buses arrive completely at random?"* With exponential gaps of mean 10, the mean wait is also 10 minutes, no matter how long ago the last bus left.
- *"Where else does this happen?"* If you sample the jobs running right now, long jobs appear too often. If you ask students about their class size, large classes are counted more often.

## What can you say about a tail without knowing the distribution?
<!-- id: stat-tail-bounds | related: stat-heavy-tails, stat-sample-mean, stat-expected-value, dc-simulation-error -->

Use a bound that holds for every distribution. It is safe but often loose.

| Bound | Needs | Says |
| --- | --- | --- |
| Markov | values of 0 or more, the mean | P(X ≥ a) ≤ mean / a |
| Chebyshev | mean and variance | at most 1 / k² lies k or more standard deviations away |
| Hoeffding | independent values between 0 and 1 | P(the average is off by t or more) ≤ 2 exp(-2nt²) |

**Example:** Response times average 200 ms with a standard deviation of 100 ms. Markov allows up to 20% of requests at 1,000 ms or more. Chebyshev lowers that to 1 / 64, or 1.6%, because 1,000 ms is 8 standard deviations away.

**Follow-ups:**

- *"How loose is Chebyshev?"* At 3 standard deviations it allows 11%. A normal distribution has 0.27% there.
- *"How many labels do you need to know an accuracy within 2 points, with 95% confidence?"* Hoeffding gives 4,612. The normal approximation gives 2,401 in the worst case, an accuracy of 50%.
