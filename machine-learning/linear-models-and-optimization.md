# Linear models, loss functions and optimization

## How does logistic regression classify?
<!-- id: ml-logistic-regression | related: ml-loss-functions, ml-regularization, ml-gradient-descent, stat-linear-regression -->

Logistic regression is a linear model for the log-odds of a class. It adds up the weighted inputs to a score $z$, and the sigmoid turns that score into a probability. The weights are chosen to make the observed labels as likely as possible, which is the same as minimizing cross-entropy. The predicted class changes where $z$ crosses a fixed value, so the boundary is linear in the inputs.

$$z = w \cdot x + b \qquad P(y = 1 \mid x) = \frac{1}{1 + e^{-z}}$$

A straight line fitted to 0 and 1 labels has two problems. Its outputs are not limited to valid probabilities. Squared error also penalizes a prediction of 1.8 for a true 1, so very clear cases pull the line away from the unclear ones.

**Example:** A model of passing a driving test has $z = -3 + 0.8 \times \text{lessons}$. After 3 lessons z is -0.6 and the probability is 0.35. After 5 lessons z is 1 and the probability is 0.73. The two outcomes are equally likely at 3 / 0.8 = 3.75 lessons.

Now try linear regression. Learners with 1 and 2 lessons failed, and learners with 3 and 4 passed. The line crosses 0.5 at 2.5 lessons. Add one learner who passed after 20 lessons, and the crossing moves to 3.2, so the learner with 3 lessons is now classified wrongly.

**Mock interview:**

**Interviewer:** In your driving test model, what does the 0.8 mean?

**Candidate:** Each extra lesson multiplies the odds of passing by e to the 0.8, about 2.2. How much the probability moves depends on the start: a lot near 50%, very little near 0% or 100%.

**Interviewer:** Does that prove that lessons help?

**Candidate:** No. People who take more lessons may differ in other ways, such as practicing at home. The weight describes an association in this data.

**Interviewer:** One feature separates the two classes perfectly. What happens in training?

**Candidate:** The loss keeps falling as that weight grows, so without a penalty the weight has no finite best value. An L2 penalty fixes this. I would also ask if the feature leaks the label.

**Interviewer:** Now there are three results: pass, fail and retake. How do you adapt the model?

**Candidate:** I give each result its own score and use softmax, so the three probabilities sum to 1.

**Interviewer:** Passing gets less likely again for learners with very many lessons. Can the model show that?

**Candidate:** Not with lessons as the only input, because the sigmoid only goes one way. With the square of lessons as a second input, the score can rise and then fall.

## What is a loss function, and which one do you choose?
<!-- id: ml-loss-functions | related: ml-logistic-regression, ml-gradient-descent, stat-linear-regression -->

A loss function turns the gap between a prediction and the truth into one number. Training minimizes it. Some people use "loss" for one example and "cost" for the average over the data plus any penalty. The choice says which mistakes hurt most.

| Loss | Used for | Behavior |
| --- | --- | --- |
| Mean squared error | Regression | Large errors dominate |
| Mean absolute error | Regression with outliers | Every unit of error counts the same |
| Huber | Regression with some outliers | Squared for small errors, absolute for large ones |
| Cross-entropy | Classification | Confident wrong answers cost a lot |
| Hinge | SVMs | Zero once a point is past the margin |

**Example:** Regression errors of 1, 1, 1 and 10 give a mean absolute error of 3.25 and a mean squared error of 25.75. For cross-entropy, giving the true class a probability of 0.9 costs 0.11, 0.5 costs 0.69, and 0.01 costs 4.61.

**Mock interview:**

**Interviewer:** How do you pick between squared and absolute error?

**Candidate:** I ask how bad a large error is. Squared error punishes it heavily, and its best constant prediction is the mean. Absolute error is robust to outliers, and its best constant is the median.

**Interviewer:** Why not use squared error for classification?

**Candidate:** With a sigmoid output, its gradient is multiplied by the sigmoid's slope. When the model is confident and wrong, that slope is almost zero, so it barely learns. With cross-entropy the slope cancels, and the gradient is just prediction minus label.

**Interviewer:** Is the loss the same as the metric?

**Candidate:** Not always. The loss must be smooth enough to optimize. The metric is what we care about, such as F1. I train on the loss and choose models by the metric.

**Interviewer:** What if one kind of mistake is ten times worse?

**Candidate:** I weight that term in the loss, or keep the loss and move the decision threshold.

## How does gradient descent work?
<!-- id: ml-gradient-descent | related: ml-learning-rate, ml-batch-vs-sgd, ml-momentum, ml-loss-functions -->

Gradient descent is an iterative way to find parameters with a low loss. At the current parameters you compute the slope of the loss for each of them, then change all of them in the downhill direction. The learning rate $\eta$ converts the slope into a distance. If it is too small, training needs many more updates than necessary. If it is too large, each update lands further from the minimum than the last.

$$w \leftarrow w - \eta \, \nabla L(w)$$

**Example:** Fit $y = wx$ to the points (1, 3) and (2, 5) with mean squared error. The gradient is $5w - 13$, so the best w is 2.6. Start at w = 0.

| Learning rate | w after 0, 1, 2 and 3 updates | Result |
| --- | --- | --- |
| 0.1 | 0, 1.3, 1.95, 2.275 | Halves the distance to 2.6 each time |
| 0.5 | 0, 6.5, -3.25, 11.375 | Jumps past 2.6, further each time |

Here any rate below 0.4 converges, because the distance to 2.6 is multiplied by $1 - 5\eta$ at each update.

**Mock interview:**

**Interviewer:** This small problem has an exact formula. Why iterate at all?

**Candidate:** For a small linear regression I would use the formula. With very many features, solving that system gets expensive, and for a neural network no such formula exists. Gradient descent needs only the slope.

**Interviewer:** How do you know when to stop?

**Candidate:** For a convex problem, when the gradient is close to zero. For a neural network, I watch the validation loss and stop when it no longer gets better.

**Interviewer:** The training loss is flat from the very first step. What could be wrong?

**Candidate:** The rate may be far too small, or the gradient may be zero, for example from dead units or a layer that is frozen by mistake. I print the gradient norm of each layer. Then I check that the model can fit ten examples perfectly.

**Interviewer:** What if the gradient is zero but the loss is still high?

**Candidate:** It could be a saddle point or a plateau: flat here, but lower somewhere else. In networks with many parameters, saddle points are common. Mini-batch noise usually moves the parameters off them.

**Interviewer:** Why do many people start with Adam?

**Candidate:** It divides each parameter's update by the typical size of its recent gradients. Parameters with tiny gradients still move, so the default settings work on many problems. Tuned SGD with momentum can match or beat it on some image tasks.

## How do you choose and schedule the learning rate?
<!-- id: ml-learning-rate | related: ml-gradient-descent, ml-momentum, ml-epoch-batch-iteration -->

The learning rate sets how far the parameters move at each update. It is often the most important hyperparameter of a neural network. A common way to choose it is to try values on a log scale, such as 0.0001, 0.001, 0.01 and 0.1, and keep the largest one that trains stably. Many runs then change it over time: a short warmup from a small value, followed by a decay.

| Loss curve | Likely cause |
| --- | --- |
| Falls very slowly | Too low |
| Jumps around or grows | Too high |
| Falls fast, then stays flat at a high value | Often a bit too high, try decay |

**Example:** Start at 0.1 and divide by 10 each time the validation loss stops improving. The large steps cover distance early, and the small steps settle near the minimum.

**Follow-ups:**

- *"Why warm up?"* Early gradients are large and unreliable, and Adam's running averages have seen little data. Small first steps avoid early damage.
- *"You double the batch size. What happens to the learning rate?"* The gradient is less noisy, so a larger rate often works. Doubling it is a common starting point for SGD, but check it on validation.

## How do batch, stochastic and mini-batch gradient descent differ?
<!-- id: ml-batch-vs-sgd | related: ml-gradient-descent, ml-epoch-batch-iteration, ml-momentum -->

They differ in how much data each update uses.

| | Data per update | Updates | Cost of one update |
| --- | --- | --- | --- |
| Batch | The full dataset | Smooth and few | High |
| Stochastic | One example | Noisy and many | Low |
| Mini-batch | A small group, often 32 to 512 | In between | Fits the hardware well |

Mini-batch is the usual choice. It gives a decent gradient estimate and uses the parallel power of a GPU. In deep learning, "SGD" usually means the mini-batch version.

**Example:** With 1,000,000 rows, batch gradient descent makes 1 update per pass over the data. Mini-batches of 100 make 10,000 updates in the same pass.

**Follow-ups:**

- *"Why shuffle the data each epoch?"* If the data is sorted by class, each batch shows one class only and its gradient is a poor estimate. Shuffling makes batches representative.
- *"Is the noise always bad?"* No. It can help the parameters leave saddle points and sharp minima.

## What are an epoch, a batch and an iteration?
<!-- id: ml-epoch-batch-iteration | related: ml-batch-vs-sgd, ml-learning-rate -->

A batch is the group of examples used for one update. An iteration, or step, is one update. An epoch is over when every training example has been used once.

$$\text{iterations per epoch} = \lceil \text{examples} / \text{batch size} \rceil$$

**Example:** 10,000 examples with batch size 32 give 312.5, so 313 iterations per epoch. The last batch has 16 examples. Ten epochs are 3,130 iterations.

**Follow-ups:**

- *"How many epochs do you train for?"* Until the validation loss stops improving. Early stopping decides this for you.
- *"What if the batch you want does not fit in memory?"* Use gradient accumulation: sum the gradients of several small batches, then make one update.

## What is momentum in neural network training?
<!-- id: ml-momentum | related: ml-gradient-descent, ml-learning-rate, ml-batch-vs-sgd -->

Momentum keeps a running sum of past gradients and moves along that sum instead of the current gradient alone. Directions that agree over many steps build up speed. Directions that flip sign cancel out. This makes progress faster in long narrow valleys of the loss.

$$v \leftarrow \beta v + \nabla L(w) \qquad w \leftarrow w - \eta v$$

**Example:** With $\beta = 0.9$ and a constant gradient, $v$ grows to $1 / (1 - 0.9) = 10$ times the gradient. The steps become ten times larger than without momentum.

**Follow-ups:**

- *"What is the risk?"* It can overshoot the minimum and swing back. With high momentum you may need a lower learning rate.
- *"How is Adam related?"* Adam combines a momentum term with a per-parameter step size based on past squared gradients. See the [Adam paper](https://arxiv.org/abs/1412.6980).
