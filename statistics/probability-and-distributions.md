# Probability and distributions

## How do you compute the probability of combined events?
<!-- id: stat-combining-probabilities | related: stat-joint-marginal-conditional, stat-bayes, stat-expected-value -->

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

## How do joint, marginal and conditional probabilities relate to each other?
<!-- id: stat-joint-marginal-conditional | related: stat-bayes, stat-combining-probabilities -->

- **Joint**, P(A, B): both happen.
- **Marginal**, P(A): A happens, whatever B does. Sum the joint over all values of B.
- **Conditional**, P(A | B): A happens, given that B did. It is P(A, B) / P(B).

**Example:** 100 visitors:

| | Bought | Did not buy | Total |
| --- | --- | --- | --- |
| Phone | 6 | 54 | 60 |
| Laptop | 8 | 32 | 40 |
| Total | 14 | 86 | 100 |

The joint P(phone, bought) is 0.06. The marginal P(bought) is 0.14. The conditional P(bought | phone) is 6 / 60 = 0.10, and P(phone | bought) is 6 / 14 = 0.43.

**Follow-ups:**

- *"Are device and buying independent here?"* No. P(bought | phone) is 0.10, but P(bought) is 0.14. Independence needs them to be equal.
- *"What is the chain rule?"* P(A, B, C) = P(A) × P(B | A) × P(C | A, B). Language models score a sentence this way, one token at a time.

## How do you use Bayes' theorem?
<!-- id: stat-bayes | related: stat-joint-marginal-conditional, stat-bayesian-vs-frequentist, ml-precision-recall -->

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
<!-- id: stat-expected-value | related: stat-distributions, stat-combining-probabilities, stat-variance -->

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

## What is a probability distribution?
<!-- id: stat-probability-distribution | related: stat-distributions, stat-histogram, stat-expected-value -->

A probability distribution says which values a random variable can take and how likely they are. A discrete variable has a probability mass function (PMF), which gives a probability for each value, and they sum to 1. A continuous variable has a probability density function (PDF). A single point has probability 0, and the chance of landing in a range is the area under the density over that range. The total area is 1.

**Example:** The number of heads in two fair flips is 0, 1 or 2 with probabilities 0.25, 0.5 and 0.25. A height has a density: the chance of exactly 170 cm is 0, but the chance of 169 to 171 cm is not.

**Follow-ups:**

- *"Can a density be larger than 1?"* Yes. A uniform variable on 0 to 0.5 has density 2 everywhere. Only the area must equal 1.
- *"What is a CDF?"* The cumulative distribution function gives P(X ≤ x). It exists for both kinds and rises from 0 to 1.

## Which distributions come up most, and what does each one model?
<!-- id: stat-distributions | related: stat-normal, stat-binomial, stat-poisson, stat-expected-value -->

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

## What is special about the normal distribution?
<!-- id: stat-normal | related: stat-distributions, stat-clt, stat-t-test -->

The normal distribution is the symmetric bell curve, set by its mean μ and standard deviation σ. The share of values near the mean is always the same: 68% lie within one σ, 95% within about two σ, and all but 0.3% within three σ. It appears often because sums and averages of many small independent effects are close to normal.

**Example:** Heights have mean 170 cm and standard deviation 10 cm. A height of 190 cm has z-score (190 - 170) / 10 = 2. About 95% of people are between 150 and 190 cm, and about 2.3% are taller than 190 cm.

**Follow-ups:**

- *"How do you check whether data is normal?"* Look at a Q-Q plot: normal data follows a straight line. A test such as Shapiro-Wilk also works, but with a large sample it flags tiny differences that do not matter.
- *"What is not normal in practice?"* Incomes, session lengths and file sizes. They have heavy right tails, so the 68-95-99.7 rule fails.

## When do you use a binomial distribution?
<!-- id: stat-binomial | related: stat-distributions, stat-poisson, stat-combining-probabilities -->

Use it to count successes in a fixed number of trials, when each trial is independent and has the same success probability p.

```math
P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}
```

The binomial coefficient counts the orders in which k successes can appear. The mean is np and the variance is np(1 - p).

**Example:** 10 users each click with probability 0.2. The chance of exactly 2 clicks is 45 × 0.2² × 0.8⁸ = 0.302. The chance of at least one click is 1 - 0.8¹⁰ = 0.893.

**Follow-ups:**

- *"What if you draw without replacement?"* The trials are no longer independent, and the count is hypergeometric. If the population is much larger than the sample, the binomial is still a good approximation.
- *"What if you count trials until the first success?"* That is geometric, with mean 1 / p.

## When do you use a Poisson distribution?
<!-- id: stat-poisson | related: stat-distributions, stat-binomial -->

Use it to count events in a fixed window of time or space, when events are independent and happen at a constant average rate λ. Its mean and variance are both λ.

```math
P(X = k) = \frac{\lambda^k e^{-\lambda}}{k!}
```

**Example:** A site has 4 errors per hour on average. The chance of an hour with no errors is e⁻⁴ = 0.018. The chance of 8 or more is about 0.051, so an hour with 8 errors is unusual but not proof of a problem.

**Follow-ups:**

- *"How does it relate to the binomial?"* It is the limit for many trials with a small p. For n = 1000 and p = 0.004, the binomial chance of zero events is 0.0182 and the Poisson gives 0.0183.
- *"How do you change the window?"* Scale the rate. 4 per hour is 2 per half hour.

## How does a computer make random numbers?
<!-- id: stat-random-numbers | related: stat-distributions, stat-bootstrap, stat-mcmc -->

Most code uses a pseudo-random number generator. It is a fixed formula that keeps an internal state, updates it on every call and returns a number computed from it. The output passes statistical tests for randomness, but it is fully determined by the starting value, the seed. The same seed gives the same sequence, which makes experiments repeatable.

**Example:** A linear congruential generator is the simplest kind. With the rule `x = (5 * x + 3) % 16` and seed 7, the output is 6, 1, 8, 11, 10, 5, 12, 15, 14, 9, 0, 3, 2, 13, 4, 7, and then it repeats. Real generators have a far longer cycle: Python's `random` module uses the Mersenne Twister, with period 2¹⁹⁹³⁷ - 1.

**Follow-ups:**

- *"How do you get a normal or exponential value from a uniform one?"* Inverse transform sampling: feed a uniform value u in [0, 1) through the inverse CDF. For the exponential that is -ln(1 - u) / λ. For the normal, the Box-Muller method turns two uniforms into two normals.
- *"Can you use this for passwords or tokens?"* No. The Mersenne Twister can be predicted after enough outputs. Use a cryptographic source, such as Python's `secrets` module.
- *"Is one seed enough to trust a result?"* It makes a run repeatable, not reliable. Run several seeds and report the spread.
