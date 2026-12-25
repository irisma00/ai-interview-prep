# Trees and ensembles

## Why do ensembles often beat a single model?
<!-- id: ml-ensembles | related: ml-bagging-boosting, ml-bias-variance, ml-reduce-overfitting -->

An ensemble combines the predictions of several models. If the models are each better than chance and make different mistakes, many of the mistakes cancel. The gain depends on diversity: ten copies of one model are no better than one. Averaging mainly lowers variance, while boosting also lowers bias.

- **Bagging:** the same algorithm on different resamples, then an average or vote.
- **Boosting:** models added one by one, each fixing earlier errors.
- **Stacking:** a second model learns how to combine the first models' outputs.

**Example:** Five classifiers are each right 70% of the time, and their errors are independent. A majority vote is right 83.7% of the time. With 25 of them it is 98.3%. Real models share errors, so the real gain is smaller.

**Follow-ups:**

- *"What are the costs?"* More compute and memory, slower predictions, and a model that is harder to explain.
- *"How do you train a stacking model without leakage?"* Train the second model on out-of-fold predictions, so no first-level model scored rows it was trained on.
- *"How do you get diversity?"* Use different data samples, features, algorithms or random seeds.

## How do bagging and boosting differ?
<!-- id: ml-bagging-boosting | related: ml-ensembles, ml-bias-variance, ml-overfitting -->

Bagging and boosting both turn many trees into one predictor, but for opposite reasons. Bagging starts with trees that are individually strong and unstable, and averages the instability away. Boosting starts with trees that are individually weak, and adds them up until the sum is strong.

| | Bagging | Boosting |
| --- | --- | --- |
| Known methods | Random forest | AdaBoost, XGBoost, LightGBM |
| Tree number 50 depends on | Its own bootstrap sample | The sum of trees 1 to 49 |
| Tree size | Large, often fully grown | Small, a few levels |
| Error it attacks | Variance | Mostly bias |
| Too many trees | Wastes time | Can overfit |
| Training on many cores | Trees can be built at the same time | Only the work inside each tree can be split |

**Example of boosting:** The targets are 10, 14 and 30. Start from their mean, 18. The errors are -8, -4 and 12, and the mean squared error is 74.7. A one-split tree predicts -6 for the first two and 12 for the third. Add half of it: the predictions become 15, 15 and 24, and the mean squared error falls to 20.7. The next tree is fitted to the new errors, -5, -1 and 6.

**Example of bagging:** Suppose each tree has an error variance of 1, and any two trees have a correlation of 0.3. The average of B trees has a variance of $0.3 + 0.7 / B$. With 100 trees that is 0.307. More trees cannot bring it below 0.3.

**Mock interview:**

**Interviewer:** Why does a random forest look at only some features at each split?

**Candidate:** Otherwise one strong feature would be at the top of nearly every tree, and the trees would be very similar. Averaging similar trees gains little. Hiding features lowers their correlation, which is the part that more trees cannot fix.

**Interviewer:** Can you check a forest without a validation set?

**Candidate:** Yes, with out-of-bag rows. A bootstrap sample leaves out about 37% of the rows, so I can score each row with only the trees that never saw it.

**Interviewer:** You halve the learning rate of a boosted model. What else changes?

**Candidate:** Each tree corrects less, so I need roughly twice as many trees. The result is often slightly better and training is slower. I let early stopping find the number.

**Interviewer:** Some of your labels are wrong. Which method worries you more?

**Candidate:** Boosting. A wrong label leaves a large error, so later trees keep trying to fit it. In a forest, that row only affects the trees that drew it, and the vote softens it.

**Interviewer:** You have one afternoon to build a model on a table with 30 columns. What is your plan?

**Candidate:** A forest with default settings gives me a reference within minutes. Then I spend the remaining time on a boosted model with early stopping, and keep it only if it wins on held-out data.
