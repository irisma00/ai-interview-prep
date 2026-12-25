# Regression

## What is linear regression, and how is it fitted?
<!-- id: stat-linear-regression | related: stat-residuals, stat-coefficients, stat-multicollinearity, ml-regularization, ml-logistic-regression -->

Regression models how a target changes with one or more inputs, to predict it or to explain it. Linear regression predicts a number as a weighted sum of the inputs plus an intercept. Ordinary least squares picks the weights that make the sum of squared errors as small as possible. With one input the solution is short:

```math
b = \frac{\text{cov}(x, y)}{\text{var}(x)}, \qquad a = \bar{y} - b\,\bar{x}
```

The usual assumptions are a linear relationship, independent errors and errors with constant variance. For tests and confidence intervals of the coefficients, normal errors matter only in small samples. The usual prediction interval for a single new value needs normal errors at any sample size, because it has to cover one new error, and more data does not make that error normal.

**Example:** Hours `[1, 2, 3, 4, 5]` and scores `[52, 58, 61, 70, 74]` give score = 46.2 + 5.6 × hours, with R² = 0.98. The prediction for 6 hours is 79.8.

**Mock interview:**

**Interviewer:** Explain linear regression to me.

**Candidate:** I predict a number from inputs by multiplying each input by a weight, adding them up and adding an intercept. The weights are the ones that minimize the sum of squared errors on the training data.

**Interviewer:** Why squared errors?

**Candidate:** They are smooth, they have a closed-form solution, and if the noise is normal they give the maximum likelihood estimate. The cost is that one outlier can pull the line. If that is a problem, I use absolute or Huber loss.

**Interviewer:** What does an R² of 0.98 tell you?

**Candidate:** The line explains 98% of the variance in the target on this data. It does not prove that the model is right or that it will predict well. R² on the training data never goes down when I add inputs, so I would check it on held-out data.

**Interviewer:** How do you check the assumptions?

**Candidate:** I plot residuals against predictions. A curve means the relationship is not linear. A funnel means the variance is not constant. For data ordered in time, I also check whether nearby residuals are correlated.

**Follow-ups:**

- *"What do you do about a funnel in the residuals?"* The coefficients are still unbiased, but the usual standard errors are wrong. Use robust standard errors, or model the log of the target.

## What are residuals, and what do they tell you?
<!-- id: stat-residuals | related: stat-linear-regression, stat-skewness -->

A residual is the actual value minus the predicted value. Residuals show what the model missed. In a good fit they look like noise around zero. A pattern means there is still structure to model.

**Example:** For the line score = 46.2 + 5.6 × hours, the prediction at 3 hours is 63.0 and the actual score is 61, so the residual is -2.0. The five residuals are 0.2, 0.6, -2.0, 1.4 and -0.2, and they sum to 0.

**Follow-ups:**

- *"Is a sum of zero a sign of a good fit?"* No. Least squares with an intercept always gives that on its training data. Look at the size and the pattern.
- *"What is the difference between a residual and an error?"* The error is the distance from the true line, which is unknown. The residual is the distance from the fitted line.
- *"Is a point with a small residual harmless?"* Not always. A point far out in x can pull the line towards itself and end up with a small residual. Check leverage or Cook's distance.

## How do you interpret regression coefficients?
<!-- id: stat-coefficients | related: stat-linear-regression, stat-multicollinearity, stat-correlation-causation -->

A coefficient is the change in the predicted target for a one-unit rise in that input, with the other inputs held fixed. The intercept is the prediction when all inputs are 0, which may have no real meaning. A category becomes 0/1 columns, and each coefficient compares that category with the one left out.

**Example:** In price = 50,000 + 1,500 × area + 20,000 × has_garage, one more square meter adds 1,500 to the predicted price. For two homes of the same area, the one with a garage is predicted 20,000 higher.

**Follow-ups:**

- *"Does the largest coefficient mark the most important input?"* Not by itself. It depends on the units. Standardize the inputs before comparing.
- *"What if the target is a log?"* A coefficient b multiplies the target by e^b per unit. For small b, that is about 100 × b percent.
- *"Does adding a garage raise the price by 20,000?"* Not proven. The coefficient is an association. Homes with garages may differ in ways the model does not include.

## What is multicollinearity, and what do you do about it?
<!-- id: stat-multicollinearity | related: stat-linear-regression, stat-coefficients, ml-regularization, ml-pca -->

Multicollinearity means some inputs can be predicted well from the others. The model cannot tell which one deserves the credit, so the coefficients get large standard errors, can change sign and move a lot when the data changes slightly. Predictions on similar data are mostly unaffected.

Detect it with the variance inflation factor (VIF). Regress one input on all the others and take the R² of that fit:

```math
\text{VIF}_j = \frac{1}{1 - R_j^2}
```

A VIF above 5 or 10 is the usual warning level.

**Example:** Two inputs have correlation 0.95. The VIF is 1 / (1 - 0.95²) = 10.3, so each standard error is √10.3 = 3.2 times larger than with uncorrelated inputs.

**Mock interview:**

**Interviewer:** You add a feature and another coefficient flips its sign. What happened?

**Candidate:** The two features are probably correlated. When they carry the same information, many pairs of weights fit almost equally well, so the individual coefficients become unstable. I would check the VIF.

**Interviewer:** Isn't a correlation matrix enough?

**Candidate:** It shows pairs only. One feature can be a combination of three others with no large pairwise correlation. VIF catches that, because it regresses each feature on all the rest.

**Interviewer:** The VIF is 12. Do you have to fix it?

**Candidate:** It depends on the goal. For prediction on similar data, I might leave it. If someone will read the coefficients, I need to act.

**Interviewer:** What are the options?

**Candidate:** Drop one of the features, combine them into one, or use ridge regression, which shrinks correlated weights together. PCA also removes the correlation, but the components are harder to explain. More data helps too.

**Follow-ups:**

- *"Why not use lasso?"* Lasso tends to keep one of a correlated group and drop the rest, and the choice can change from sample to sample. That is fine for a compact model and bad for explaining which feature matters.

## What is a loss function?
<!-- id: stat-loss-function | related: ml-loss-functions, stat-linear-regression, ml-logistic-regression -->

A loss function turns the gap between predictions and true values into one number that training tries to make small. The choice says which mistakes are costly: squared error punishes large misses most, absolute error treats every unit of error the same, and cross-entropy punishes confident wrong probabilities.

**Example:** Errors of 1 and 10 have squared losses of 1 and 100, but absolute losses of 1 and 10. One outlier therefore dominates a squared loss.

The common losses and when to use each are in the machine learning notes, under the id `ml-loss-functions`.
