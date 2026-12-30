# Machine learning fundamentals

## How do supervised, unsupervised and reinforcement learning differ?
<!-- id: ml-learning-types | related: ml-generative-vs-discriminative, ml-loss-functions -->

They differ in the signal the model learns from. Supervised learning has a correct label for each example. Unsupervised learning has inputs only and looks for structure. Reinforcement learning has an agent that acts, receives rewards, and learns which actions pay off over time.

| | Learns from | Typical tasks |
| --- | --- | --- |
| Supervised | Inputs with labels | Classification, regression |
| Unsupervised | Inputs only | Clustering, dimensionality reduction, density estimation |
| Reinforcement | Rewards that follow actions | Games, robot control, ad bidding |

**Example:** For an online shop, predicting if an order will be returned is supervised. Grouping customers by behavior is unsupervised. Choosing which offer to show, and learning from each purchase, is reinforcement learning.

**Follow-ups:**

- *"What is self-supervised learning?"* The labels come from the data itself. A language model that predicts the next word needs no human labels.
- *"What is semi-supervised learning?"* A small labeled set is combined with a large unlabeled set.
- *"What makes reinforcement learning hard?"* Rewards can arrive long after the action that caused them. The agent must also balance trying new actions against using the best known one.

## What is the difference between instance-based and model-based learning?
<!-- id: ml-instance-vs-model-based | related: ml-feature-scaling, ml-logistic-regression -->

An instance-based method stores the training examples and compares each new point with them. A model-based method uses the examples to fit parameters, then predicts from the parameters alone. The first is cheap to train and expensive to query. The second is the reverse.

| | Instance-based | Model-based |
| --- | --- | --- |
| Example | k-nearest neighbors | Logistic regression, neural network |
| Training | Store or index the data | Minimize a loss |
| Prediction | Search the stored data | Evaluate a function |
| Adding new data | Append it | Retrain or update |

**Example:** To price a house, k-nearest neighbors averages the prices of the 5 most similar sold houses. Linear regression multiplies size, age and location by learned weights.

**Follow-ups:**

- *"Why is k-nearest neighbors slow at prediction?"* A plain search compares the query with every stored row. Approximate nearest neighbor indexes make it faster and give up a little accuracy.
- *"What does k control?"* A small k follows noise, so variance is high. A large k smooths too much, so bias is high.

## What is the difference between a generative and a discriminative model?
<!-- id: ml-generative-vs-discriminative | related: ml-logistic-regression, ml-gan, stat-bayes -->

A generative classifier models how the data of each class is produced: $P(x \mid y)$ and $P(y)$. It then uses Bayes' rule to get $P(y \mid x)$. A discriminative classifier learns $P(y \mid x)$, or just the boundary, directly. Discriminative models often classify better when data is plentiful. Generative models can also sample new data.

**Example:** For spam, naive Bayes learns how often each word appears in spam and in normal mail. Logistic regression learns only which words push the decision toward spam.

**Follow-ups:**

- *"When would a generative classifier win?"* With little training data, if its assumptions are roughly right. It can also handle missing features by summing over them.
- *"Name some of each."* Generative: naive Bayes, Gaussian mixtures, hidden Markov models. Discriminative: logistic regression, SVMs, most neural classifiers.

## What is the Turing test?
<!-- id: ml-turing-test | related: ml-learning-types -->

Alan Turing proposed it in 1950 as a practical replacement for the question "can machines think?". A judge exchanges text messages with a human and a machine. If the judge cannot reliably tell which is which, the machine passes. The test measures whether behavior looks human. It does not measure understanding or accuracy.

**Example:** A chatbot that makes typing mistakes and avoids hard questions may fool a judge without being useful.

**Follow-ups:**

- *"Why is it a poor metric for a product?"* It rewards sounding human. A product needs correct, safe and useful answers, which are measured with task metrics.
- *"What is the Chinese room argument?"* John Searle's objection: a system could follow rules that produce good answers without understanding any of them.

## How can you tell that a model overfits?
<!-- id: ml-overfitting | related: ml-reduce-overfitting, ml-bias-variance, ml-data-splits -->

An overfitted model has memorized its training examples, including their random errors, so it predicts new cases worse than a more restrained model would. You need data that the model did not train on to see it. Track the loss on both sets as training goes on: the point where the validation curve turns upward marks the start of overfitting.

**Example:** A boosted tree model predicts hourly bike rentals.

| Trees | Training error (rentals) | Validation error (rentals) |
| --- | --- | --- |
| 50 | 41 | 46 |
| 150 | 27 | 38 |
| 400 | 12 | 58 |

The last 250 trees cut the training error by more than half and made real forecasts worse. The 150-tree model is the one to keep.

**Mock interview:**

**Interviewer:** I give you a trained model and its training score. Can you tell me if it overfits?

**Candidate:** Not from that number alone. I need its score on held-out data, and ideally the score of a simpler model on the same data.

**Interviewer:** The held-out score is slightly worse than the training score. Is that a problem?

**Candidate:** Not by itself. Almost every model does a little better on data it has seen. I worry when a simpler or shorter-trained model beats it on held-out data.

**Interviewer:** Validation loss climbs, but validation accuracy stays flat. How is that possible?

**Candidate:** Accuracy only checks which side of the threshold a prediction is on. Loss also looks at confidence. The model is probably getting more confident on the cases it gets wrong. That is an early form of overfitting, and it matters if I use the probabilities.

**Interviewer:** What if validation looks better than training?

**Candidate:** Dropout or augmentation may make the training task harder. The validation set may also be small or easier. I would check how it was sampled.

## How do you reduce overfitting?
<!-- id: ml-reduce-overfitting | related: ml-overfitting, ml-regularization, ml-cross-validation, ml-dropout, ml-data-augmentation -->

Give the model less freedom, or give it more evidence. Which one to choose depends on what is cheap in your project.

| Fix | How it helps | What it costs |
| --- | --- | --- |
| Stronger weight penalty | Keeps the fitted function smooth | One setting to tune |
| Stop training earlier | Ends before noise is learned | Needs a validation set |
| Smaller model or fewer inputs | Leaves less room to memorize | May miss real patterns |
| Pretrained model | Fewer weights must be learned from your data | Needs a related source task |
| Augmentation | Shows more variety | Changes must keep labels valid |
| New labeled data | Makes chance patterns rarer | Time and money |
| Averaging several models | Cancels part of their individual noise | Slower predictions |

**Example:** A degree-9 polynomial is fitted to 12 noisy samples of a sine curve, with an L2 penalty of strength $\lambda$. The noise has a standard deviation of 0.3, so no model can get a test RMSE much below 0.3.

| $\lambda$ | Training RMSE | Test RMSE |
| --- | --- | --- |
| 0 | 0.04 | 1.03 |
| 0.01 | 0.10 | 0.32 |
| 1 | 0.31 | 0.50 |
| 100 | 0.64 | 0.76 |

A light penalty removes most of the test error. A heavy one makes the curve too flat.

**Mock interview:**

**Interviewer:** You train a network on 300 recordings to recognize bird species. It is perfect on those and poor on new ones. Where do you start?

**Candidate:** 300 recordings are very few for a network trained from zero. I would take a pretrained audio model, freeze most of it, and train only a small output layer.

**Interviewer:** You cannot use pretrained models. Now what?

**Candidate:** I would shrink the network and augment the audio with background noise and small time shifts. I would also compare it with a simple model on hand-made features, which may well win at this size.

**Interviewer:** You have budget for 200 more recordings. Which ones do you collect?

**Candidate:** I look at the validation errors first. If most come from two species or one type of microphone, I collect those cases.

**Interviewer:** After your changes, training accuracy dropped to 90%. Did you break the model?

**Candidate:** Only if held-out accuracy dropped too. Losing some training accuracy is expected when I limit the model. I judge the change on new recordings.

## What are underfitting and the bias-variance tradeoff?
<!-- id: ml-bias-variance | related: ml-overfitting, ml-regularization, ml-bagging-boosting -->

Imagine training the same kind of model on many different samples of the data. Bias is how far the average of those models is from the truth. Variance is how much the single models differ from each other. A rigid model has high bias and underfits: it does poorly even on its own training data. A flexible model has low bias, but its result depends heavily on which sample it got.

For squared error, the expected error splits into three parts:

$$\text{error} = \text{bias}^2 + \text{variance} + \text{noise}$$

**Example:** You estimate a true value of 1 from 4 readings, each with a standard deviation of 2. The plain average has bias 0 and variance 4 / 4 = 1, so its squared error is 1. Now halve that average. The bias is -0.5 and the variance is 0.25, so the squared error is 0.25 + 0.25 = 0.5. Accepting some bias cut the error in half.

**Mock interview:**

**Interviewer:** Take k-nearest neighbors. How does k move bias and variance?

**Candidate:** With k = 1 the prediction copies one noisy neighbor, so variance is high and bias is low. If k is the whole dataset, every query gets the same average, so variance is tiny and bias is high.

**Interviewer:** You can only see errors, not bias and variance. How do you tell which one dominates?

**Candidate:** I plot training and validation error against the amount of training data. If the curves have met at a bad value, it is bias. If a wide space remains between them, it is variance.

**Interviewer:** They have met at a bad value, and a colleague wants to double the dataset. Do you agree?

**Candidate:** No. The curves are flat, so extra rows will change little. I would first look for missing inputs or try a richer model.

**Interviewer:** How do you know that the value is bad, and not the best possible?

**Candidate:** I need a reference for the noise, such as how often two human labelers disagree. If the model is already at that level, there is little left to gain.

**Interviewer:** Do very large neural networks follow this picture?

**Candidate:** Not always. Test error can rise as the model grows and then fall again once it is far larger than needed to fit the data. This is called double descent.

## What is regularization, and how do L1 and L2 differ?
<!-- id: ml-regularization | related: ml-reduce-overfitting, ml-logistic-regression, ml-dropout, stat-correlated-features -->

Regularization means adding a preference for simple solutions to training, so that the model does not follow every detail of the data. With a weight penalty, a weight may only be large if it lowers the prediction error enough to pay for itself. L1 charges for the absolute size of a weight, and L2 charges for its square. The factor $\lambda$ sets the price.

$$\text{L1: } \lambda \sum_j |w_j| \qquad \text{L2: } \frac{\lambda}{2} \sum_j w_j^2$$

| | L1, also called lasso | L2, also called ridge |
| --- | --- | --- |
| Small weights | Removed | Kept, but smaller |
| Large weights | Reduced by a constant amount | Reduced in proportion to their size |
| Two near-copies of a feature | Often keeps one | Shares the weight between them |
| Good fit | Few features matter | Most features carry some signal |

**Example:** Take uncorrelated, standardized features and $\lambda = 0.5$, with half the mean squared error as the loss. Without a penalty the weights are 3.0, 0.8 and -0.3.

- L1 subtracts 0.5 from each size and stops at zero: 2.5, 0.3 and 0.
- L2 divides each weight by 1.5: 2.0, 0.53 and -0.2.

**Mock interview:**

**Interviewer:** A hospital wants a risk score that uses as few lab tests as possible. Which penalty do you pick?

**Candidate:** L1, because it can remove tests from the model completely. With L2 the hospital would still need to run every test.

**Interviewer:** Where do those zeros come from?

**Candidate:** Near zero, the slope of the absolute value is still $\lambda$, while the slope of the square is almost nothing. So a weak feature cannot justify any L1 cost, but a tiny L2 cost is easy to justify.

**Interviewer:** You refit on another month of data and L1 selects different tests. Why?

**Candidate:** Some tests probably carry the same information, so a small change in the data decides which one stays. I would repeat the fit on resampled data and keep the tests that are chosen most of the time. Elastic net, which adds both penalties, is another option.

**Interviewer:** Do you penalize the intercept?

**Candidate:** Usually not. It only sets the base level of the prediction, and shrinking it would pull all predictions toward an arbitrary value.

**Interviewer:** What does the model become if $\lambda$ is huge?

**Candidate:** All weights go to zero or close to it, and only the intercept is left. It predicts the average for everyone, which is underfitting. I search $\lambda$ over several powers of ten with cross-validation.
