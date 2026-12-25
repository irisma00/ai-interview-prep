# Model evaluation

## What are the training, validation and test sets for?
<!-- id: ml-data-splits | related: ml-cross-validation, ml-data-leakage, ml-split-bug, ml-overfitting -->

Each set answers a different question. Training data answers "which parameters fit?". Validation data answers "which version of the model should I keep?". Test data answers "how well will the chosen version do on new cases?". The last answer is only fair if the test data had no influence on the first two.

**Example:** Thirty models guess yes or no at random, so each has a true accuracy of 50%. You score all of them on 200 validation rows and keep the winner. On average, the winner scores about 57%. Nothing was learned: the 7 extra points come only from picking the best of 30. On a fresh test set it falls back to about 50%.

**Mock interview:**

**Interviewer:** A teammate reports the validation score of their best model as the expected performance. Any objection?

**Candidate:** Yes. That score helped to select the model, so it is probably a bit too high. The more versions they compared, the larger the effect. I would ask for a score on data that nobody used for a decision.

**Interviewer:** How large should the test set be?

**Candidate:** Large enough for the difference I care about. For an accuracy near 90%, 1,000 test rows give a standard error of about 1 point. That cannot settle a difference of half a point.

**Interviewer:** You predict the energy use of buildings, with hourly rows from 80 buildings. How do you split?

**Candidate:** It depends on the use. For buildings the model has never seen, I put whole buildings in one set. For future hours of the same buildings, I cut by date.

**Interviewer:** You look at the test result, do not like it, and change the model. What now?

**Candidate:** The test set has now guided a decision, so it works as validation data. I need new untouched data for the final number, or I must at least report what I did.

## How does k-fold cross-validation work?
<!-- id: ml-cross-validation | related: ml-stratified-cv, ml-data-splits, ml-data-leakage, dc-k-fold -->

Cross-validation lets every row serve for both training and validation, but never in the same round. You divide the rows into k groups, called folds. In each of k rounds, one fold is held out for scoring and the model is trained on the rest. The mean of the round scores is the estimate. Use it when a single validation set would be too small to trust. Skip it when one training run is already very expensive.

**Example:** You have 240 apartments and use 4 folds, so every round trains on 180 and scores on 60. The mean absolute errors of the rent predictions are 31, 28, 35 and 30 euros. Their mean is 31 euros and their standard deviation is 2.9. A rival model with a mean of 30 is not clearly better.

**Mock interview:**

**Interviewer:** Why not hold out 60 apartments once and be done?

**Candidate:** The result would depend on which 60 I happened to draw. In a set this small, a few unusual apartments can move the error a lot. With folds, all 240 get scored.

**Interviewer:** Then why not use 240 folds?

**Candidate:** That is leave-one-out. It is a valid choice, but it needs 240 training runs. With 5 or 10 folds I usually learn enough for far less compute.

**Interviewer:** Some apartments are in the same building. Does that matter?

**Candidate:** Yes. Neighbors have similar rents, so the model could look up the building instead of learning what drives the price. I assign whole buildings to folds.

**Interviewer:** You use the folds to tune 50 settings. Is the best mean score an honest estimate?

**Candidate:** It is a little optimistic, because I selected on it. I would keep a separate test set, or use nested cross-validation: inner folds tune, and outer folds only score.

**Interviewer:** What do you deploy in the end?

**Candidate:** One new model, fitted on all 240 rows with the settings I selected. The fold models only existed to measure.

## What is stratified cross-validation, and when should you use it?
<!-- id: ml-stratified-cv | related: ml-cross-validation, ml-class-imbalance, dc-k-fold -->

Stratified cross-validation builds folds that each keep the class ratio of the full dataset. Use it for classification, above all when a class is rare or the dataset is small. Plain random folds can leave a fold with very few or no examples of the rare class, and then its score means little.

**Example:** A dataset has 100 rows and 10 positives. With 5 stratified folds, every fold has 2 positives and 18 negatives. With plain folds, one could have 0 positives, so its recall is undefined.

**Follow-ups:**

- *"Can you stratify a regression target?"* Yes. Cut the target into bins, such as quintiles, and stratify on the bins.
- *"When is stratifying not enough?"* When rows are related. Rows from one patient must stay in one fold, so you need grouped folds, and you can combine both.

## Two models are compared with a random split made anew for each one. What is wrong?
<!-- id: ml-split-bug | related: ml-data-splits, ml-data-leakage -->

Take this helper, called once before each model is trained:

```python
def split(df):
    r = np.random.rand(len(df))
    return df[r < 0.8], df[r >= 0.8 & r < 0.9], df[r >= 0.9]
```

Each call draws new random numbers, so each model gets different training, validation and test rows. A score difference may come from the split and not from the model. Also, a row used to test the first model may be used to train the second, so the test set is no longer held out for the project.

There is a second bug. In Python, `&` binds more tightly than `>=`, so the middle filter raises a `TypeError`. Each comparison needs its own parentheses.

```python
def split(df, seed=0):
    r = np.random.default_rng(seed).random(len(df))
    return df[r < 0.8], df[(r >= 0.8) & (r < 0.9)], df[r >= 0.9]
```

The best fix is to split once, save the row ids, and use the same split for every model.

**Follow-ups:**

- *"Is a fixed seed enough?"* Only while the rows and their order stay the same. If data is added, assign each row by a hash of its id, so old rows never move between sets.
- *"How else can you reduce luck in the comparison?"* Use the same cross-validation folds for both models and compare them fold by fold.

## What are precision, recall and F1, and when is accuracy misleading?
<!-- id: ml-precision-recall | related: ml-roc-auc, ml-class-imbalance, dc-precision-recall-f1 -->

Precision is the share of the model's alarms that are real. Recall is the share of the real cases that got an alarm. F1 combines both into one number and is only high when both are high.

$$P = \frac{TP}{TP + FP} \qquad R = \frac{TP}{TP + FN} \qquad F_1 = \frac{2PR}{P + R}$$

Accuracy counts all correct answers, including the easy "nothing here" ones. When real cases are rare, those easy answers fill the score and hide the misses.

- **Precision comes first** when acting on an alarm is expensive or harmful, such as locking a customer's account.
- **Recall comes first** when a miss is dangerous, such as a gas leak detector.

**Example:** A factory checks 5,000 parts, and 50 are cracked. The model rejects 60 parts, 45 of them cracked.

| Metric | Calculation | Value |
| --- | --- | --- |
| Precision | 45 / 60 | 0.75 |
| Recall | 45 / 50 | 0.90 |
| F1 | 2 × 0.75 × 0.90 / 1.65 | 0.82 |
| Accuracy | (5,000 - 15 - 5) / 5,000 | 0.996 |

A model that never rejects a part has an accuracy of 0.990. By accuracy the two look almost equal, yet one finds 45 cracks and the other finds none.

**Mock interview:**

**Interviewer:** The factory manager asks if this model is good. What do you say?

**Candidate:** I put it in their terms. It catches 9 of 10 cracked parts, and 1 of 4 rejected parts was fine. Then I ask what a missed crack costs compared with a wasted part.

**Interviewer:** A missed crack costs 100 times more. What do you change?

**Candidate:** I reject parts at a lower score. That catches more cracks and wastes more good parts. I pick the threshold with the lowest total cost on validation data.

**Interviewer:** Can I get perfect recall?

**Candidate:** Yes, by rejecting everything. Precision is then 50 / 5,000, or 1%. So recall means little without precision next to it.

**Interviewer:** What would F1 be for that model?

**Candidate:** About 0.02. An ordinary average of 0.01 and 1 is about 0.5, which would make a useless model look mediocre. F1 is pulled down by the weaker of the two.

**Interviewer:** The supplier improves and only 10 of 5,000 parts are cracked. What happens to your metrics?

**Candidate:** If cracks look the same as before, recall should hold. Precision drops, because there are fewer cracks to find and about as many false alarms.

## What is a ROC curve, and when would you use PR-AUC instead?
<!-- id: ml-roc-auc | related: ml-precision-recall, ml-class-imbalance, dc-auc -->

A ROC curve shows what a classifier gives up as its threshold moves: recall on one axis, and the share of negatives that are wrongly flagged on the other. The area under it, the AUC, measures ranking. It is the fraction of positive and negative pairs in which the positive has the higher score, with ties counted as half. Coin-flip scores give about 0.5.

Neither axis depends on how many negatives there are for each positive. PR-AUC uses precision, which does. Choose PR-AUC when positives are rare and people act on the flagged items.

**Example:** Three positives score 0.9, 0.6 and 0.4. Four negatives score 0.7, 0.5, 0.3 and 0.2. The positives win 4, 3 and 2 comparisons, so the AUC is 9 / 12 = 0.75. Now repeat every negative 100 times:

| | 4 negatives | 400 negatives |
| --- | --- | --- |
| ROC-AUC | 0.75 | 0.75 |
| Precision when all 3 positives are found | 3 / 5 = 0.60 | 3 / 203 = 0.01 |
| PR-AUC, as average precision | 0.76 | 0.34 |

The ranking is equally good in both cases, but the second one is far harder to use.

**Mock interview:**

**Interviewer:** You multiply all scores by 10. What happens to the AUC?

**Candidate:** Nothing. Only the order counts, and the order is the same. For that reason AUC also says nothing about whether the scores are good probabilities.

**Interviewer:** Model A has a higher AUC than model B. Do you always ship A?

**Candidate:** No. The curves can cross. If the team can review only the top 100 cases a day, I compare the models on their top 100. B may win there.

**Interviewer:** Is a PR-AUC of 0.30 bad?

**Candidate:** I compare it with the share of positives, which is what random scores get on average. With 1% positives, 0.30 is far above chance. With 30% positives, it is no better than guessing.

**Interviewer:** Your validation AUC is 0.08. What do you do?

**Candidate:** I look for a bug before anything else. The model separates the classes well but in the wrong direction. Often the code reads the probability of the wrong class.

## What can you do when one class is rare?
<!-- id: ml-class-imbalance | related: ml-precision-recall, ml-stratified-cv, ml-data-leakage -->

First ask if there is a real problem. Imbalance hurts for two reasons: there are few examples of the class you care about, and an ordinary loss gives that class little influence. Start with a plain model and a metric that looks at the rare class. Then change one thing at a time.

| Step | What it does | Watch out for |
| --- | --- | --- |
| Lower the threshold | Flags more cases, no retraining | More false alarms |
| Weight the loss | Gives rare examples more influence | Probabilities are no longer calibrated |
| Drop common examples | Faster training | Loses information |
| Repeat or synthesize rare examples | More rare cases per batch | Memorizing a few rows |
| Label more rare cases | Adds real information | Cost |

**Example:** Of 20,000 pump readings, 160 come shortly before a breakdown. The usual balanced weight is $n / (2 n_c)$, where $n_c$ is the size of the class. It gives 62.5 to a breakdown reading and 0.504 to a normal one, a ratio of 124. Each class then adds the same total weight of 10,000 to the loss.

**Mock interview:**

**Interviewer:** Your pump model never predicts a breakdown. Is it broken?

**Candidate:** Maybe not. With so few breakdowns, its probabilities may all be below 0.5 and still rank the pumps well. I would check the ranking first and then set a lower threshold.

**Interviewer:** How do you choose that threshold?

**Candidate:** From the workload. If technicians can inspect 20 pumps a week, I set it so that about 20 are flagged, and I report how many breakdowns that catches.

**Interviewer:** You keep all breakdowns but only 5% of the normal readings for training. The model now says 50%. What is the real probability?

**Candidate:** Much lower. The odds in the sample are 1 to 1. In reality there are 20 times as many normal readings, so the odds are 1 to 20, which is about 4.8%.

**Interviewer:** Do you apply the same 5% sampling to the test data?

**Candidate:** No. I test on the mix the pumps really produce. Otherwise I would report far fewer false alarms per breakdown than the technicians will see.

**Interviewer:** What if you have only 8 breakdowns in total?

**Candidate:** Then no trick will give a reliable classifier. I would treat it as anomaly detection on normal readings, and collect more breakdown data.

## How does data leakage happen, and how do you prevent it?
<!-- id: ml-data-leakage | related: ml-data-splits, ml-cross-validation, ml-feature-scaling -->

A model has leakage when it was built or scored with knowledge it cannot have in real use. The offline score is then too high, and nobody notices until launch. For every input, ask: at the moment of the prediction, would I know this value?

| Type | How it happens | Prevention |
| --- | --- | --- |
| Target | An input is recorded after the outcome, or because of it | Check the time stamp of each input |
| Time | The model trains on days later than those it is scored on | Split by date |
| Group | Records of one person or device are in several sets | Split by person or device |
| Preparation | Imputing, scaling or selecting used the held-out rows | Fit these steps inside each training fold |

**Example:** Take 80 rows with 3,000 random features and random labels, so no model can beat 50%. Someone picks the 15 features that differ most between the classes, using all rows, and then runs 5-fold cross-validation. In 200 simulated runs, the average accuracy was 88%. With the selection done inside each fold, it was 49%. [The Elements of Statistical Learning](https://hastie.su.domains/ElemStatLearn/), section 7.10.2, describes the same trap.

**Mock interview:**

**Interviewer:** You forecast the daily sales of an ice cream shop. One input is a 7-day average of sales, centered on the day. Is that fine?

**Candidate:** No. A centered window contains the day itself and the three days after it. I would use only the days before the forecast is made.

**Interviewer:** Is the day's temperature a safe input?

**Candidate:** Only in the form I will have. In the morning I have a forecast and not the measured value. So I should train on old forecasts, or the model will trust the temperature too much.

**Interviewer:** The offline error is 5% and the live error is 15%. How do you find out if leakage is the cause?

**Candidate:** I rebuild the inputs for some past days using only what was stored at that time, and compare them with the training table. Any column that differs is a suspect. If all match, I look at whether customers or prices changed.

**Interviewer:** How would you stop this from happening again?

**Candidate:** I would store the time at which each value became known and have the training code reject anything later than the prediction time. The preparation steps go into the same pipeline object as the model.
