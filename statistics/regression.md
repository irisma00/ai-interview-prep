# Regression

## What is a loss function?
<!-- id: stat-loss-function | related: ml-loss-functions, stat-squared-error, ml-logistic-regression -->

A loss function turns the gap between predictions and true values into one number that training tries to make small. The choice says which mistakes are costly: squared error punishes large misses most, absolute error treats every unit of error the same, and cross-entropy punishes confident wrong probabilities.

**Example:** Errors of 1 and 10 have squared losses of 1 and 100, but absolute losses of 1 and 10. One outlier therefore dominates a squared loss.

The common losses and when to use each are in the machine learning notes, under the id `ml-loss-functions`.

## Why does linear regression minimize squared errors?
<!-- id: stat-squared-error | related: stat-max-likelihood, stat-influential-points, stat-loss-function, ml-logistic-regression, dc-fit-line -->

There are three reasons. The solution has a closed form, $\hat{\beta} = (X^T X)^{-1} X^T y$, if no feature is an exact combination of the others. It estimates the mean of y for given features, which is often what you want. And if the noise is normal with constant variance, it is the maximum likelihood estimate. Normal noise is not required for the fit itself. Without it, least squares still has the smallest variance of all linear unbiased estimators, if the errors have mean zero, equal variance and no correlation.

**Example:** For the values 1, 2 and 9, a model with only a constant predicts their mean, 4, when it minimizes squared errors. When it minimizes absolute errors, it predicts their median, 2.

**Mock interview:**

**Interviewer:** Why square the errors? Why not take absolute values?

**Candidate:** It depends on what I want to predict. Squares give the mean, absolute values give the median. For a total budget I want the mean.

**Interviewer:** Must the errors be normal?

**Candidate:** Not to fit the line. Normal errors make the usual intervals exact in small samples. In larger ones the central limit theorem helps.

**Interviewer:** The errors grow with the prediction. Does the line break?

**Candidate:** The line stays unbiased if its form is right. The usual standard errors are wrong, though. I would use robust ones, or model the log of y if the errors grow in proportion.

**Interviewer:** How do you notice it?

**Candidate:** I plot the residuals against the predictions. A funnel shows changing variance. A curve shows that the form is wrong, which is the more serious problem.

## Two features carry the same signal. What happens to their coefficients?
<!-- id: stat-correlated-features | related: stat-squared-error, stat-bad-controls, ml-regularization, ml-categorical-encoding, ml-pca -->

Their sum is well known, but the split between them is not. Moving weight from one to the other barely changes the predictions, so single coefficients get large standard errors and may even flip sign. Predictions stay fine as long as new data has the same correlation. This is multicollinearity. The variance inflation factor measures it: $1 / (1 - R^2)$, where R² comes from predicting one feature from the others.

**Example:** In a simulation, y is 2 times a signal plus noise. Both have a standard deviation of 1. Two features measure that signal, with a correlation of 0.995. Over 2,000 samples of 100 rows, each coefficient has a standard deviation of 1.0. Their sum has one of 0.1, the same as with the first feature alone.

**Mock interview:**

**Interviewer:** You add the living area in square feet next to the one in square meters. What happens?

**Candidate:** They are exact copies up to a factor, so there is no unique solution. The software drops one, reports an error, or returns one of many equal fits.

**Interviewer:** Now it is living area and number of rooms.

**Candidate:** They are correlated, but not copies. The price prediction works. The coefficient of rooms now means "one more room in the same area", so it can be negative: the rooms are smaller.

**Interviewer:** I only want predictions. Do I care?

**Candidate:** Not much. Ridge regression makes the coefficients stable. I would check that the link between area and rooms is the same in the new data.

**Interviewer:** And if I want to explain prices?

**Candidate:** Then I choose the features from the question. I would not drop one only because its p-value is large: together they may matter a lot.

## One point changes the slope. What do you do?
<!-- id: stat-influential-points | related: stat-squared-error, stat-mean-vs-median, ml-ransac, dc-iqr-outliers -->

Look at the point before you touch it. A point changes the fit if it lies far out in the features, which is called leverage, and also far from the line that the others follow. Fix it if it is an error. If it is real, report the fit with and without it, or use a method that can ignore a few points, such as RANSAC. Delete it only for a reason that you would also accept if the result went the other way.

**Example:** Five points (1, 2), (2, 4), (3, 5), (4, 4) and (5, 5) have a slope of 0.6. One more point at (15, 1) turns the slope to -0.18.

**Follow-ups:**

- *"Does a large residual find such points?"* Not always. A point with high leverage pulls the line toward itself, so its residual can be small. Cook's distance combines both.
- *"Does Huber loss help here?"* No. It limits large residuals, not leverage. In this example the slope stays near -0.2. RANSAC or a check of the feature range works better.

## How do you read a model with an interaction?
<!-- id: stat-interaction | related: stat-correlated-features, stat-log-scale, stat-simpson -->

An interaction means that the effect of one feature depends on another. In $y = b_0 + b_1 x + b_2 g + b_3 x g$, the slope of x is $b_1 + b_3 g$. So $b_1$ alone is the slope only where g is 0. Do not read a main effect without its interaction.

**Example:** Sales = 100 + 2 × ads + 30 × weekend + 3 × ads × weekend. One more unit of ads adds 2 on weekdays and 5 on weekends. With 10 units of ads, the weekend adds 30 + 3 × 10 = 60.

**Follow-ups:**

- *"b₁ is not significant. Can you drop it and keep the interaction?"* Usually not. That forces the slope to be exactly 0 where g is 0, and the result then depends on how g is coded.
- *"Why center the features?"* So that 0 means "average". Then the main effect is the slope for an average case. The predictions do not change.
- *"Do tree models need interaction terms?"* No. A split below another split can act differently in each branch, so a tree can learn interactions by itself.

## What does R squared not tell you?
<!-- id: stat-r-squared | related: stat-squared-error, stat-forecast-baseline, dc-regression-metrics -->

R² is the share of the variance of y that the model explains in this data. It does not say if the model is right, if it will work on new data, or if a feature causes anything. On the training data it never falls when you add a feature to a linear model fitted with least squares, even a random one. It also depends on how spread out the features are.

**Example:** y is 2x plus noise with a variance of 1. If x has a variance of 1, R² is 4 / 5 = 0.8. If you only sample a narrow range where x has a variance of 0.25, R² is 0.5. The line and the noise are the same.

**Follow-ups:**

- *"What does a negative R² mean?"* On new data, the model is worse than always predicting the mean of that data.
- *"Is 0.1 bad?"* Not always. A single purchase is hard to predict, but a small real effect can still be worth a lot.
- *"What do you report instead?"* The error in real units on held-out data, next to a simple baseline.

## Why do the worst cases improve without any treatment?
<!-- id: stat-regression-to-mean | related: stat-diff-in-diff, stat-selection-bias, stat-peeking -->

A very bad result is usually part real and part bad luck. The luck does not repeat, so the next result is closer to the average. This is regression to the mean. It happens whenever two measurements are not perfectly correlated, and it makes any action on the worst cases look useful. Use a control group picked in the same way.

**Example:** Test scores have a mean of 70 and a standard deviation of 10, and two tests correlate at 0.5. For normal scores, the worst 10% average 52 on the first test. With no help at all, they average 61 on the second.

**Mock interview:**

**Interviewer:** We coached the 10% of agents with the lowest scores, and they went from 52 to 61. Did the coaching work?

**Candidate:** I cannot tell yet. They were chosen for a low score, so part of the rise would come anyway.

**Interviewer:** How large is that part?

**Candidate:** It depends on how strongly two scores of one agent correlate. The average is 70. With a correlation of 0.5, half of the gap of 18 points closes by itself. That alone gives 61.

**Interviewer:** So the coaching did nothing?

**Candidate:** The data fits "no effect", but I have no comparison. I would take the lowest 10% again, coach a random half, and compare the halves.

**Interviewer:** We can't refuse coaching to anyone.

**Candidate:** Then I would coach them in a random order. Those who are still waiting are the control group.
