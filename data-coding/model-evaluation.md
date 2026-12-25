# Model evaluation

Hold data back, score predictions, and find mistakes in scoring code. Scores for ranked lists are in [`ranking-metrics.md`](ranking-metrics.md). Code: [`model_evaluation.py`](model_evaluation.py).

## How do you hold out rows and keep each label with its features?
<!-- id: dc-train-test-split | related: dc-stratified-split, dc-k-fold, ml-data-splits, ml-overfitting -->

**Task:** Write `train_test_split(features, labels)` with a chosen test share and a repeatable shuffle.

```python
import random


def train_test_split(features, labels, test_share=0.25, seed=0):
    """Return two lists of (feature, label) pairs: train and test."""
    if len(features) != len(labels):
        raise ValueError("features and labels must have the same length")
    pairs = list(zip(features, labels))
    random.Random(seed).shuffle(pairs)
    cut = round(len(pairs) * test_share)
    return pairs[cut:], pairs[:cut]
```

```pycon
>>> texts = ["free pills", "see you at 6", "invoice", "win a car", "lunch?", "minutes", "hot deal", "thanks"]
>>> spam = [1, 0, 0, 1, 0, 0, 1, 0]
>>> train, test = train_test_split(texts, spam)
>>> test
[('lunch?', 0), ('see you at 6', 0)]
>>> len(train), len(test)
(6, 2)
```

**How it works:** `zip` ties each label to its features before anything moves. Then the shuffle cannot separate them. The first share of the shuffled pairs becomes the test part. A private `random.Random(seed)` makes the split repeatable and leaves the global generator alone.

**Edge cases:**
- For a very small list the rounded test size can be 0. Check the sizes before you train.
- Lists of different length: `zip` would silently drop the extra items, so compare the lengths first.
- The split copies references, not the rows. For large arrays, shuffle row numbers and select with them.

**Follow-ups:**
- *When does a random split give a misleading score?* When rows are related. Several photos of the same patient should all be on one side, or the model is rewarded for recognizing the patient.
- *And for data with dates?* Cut at a date. The model will be used on days that come after its training data, so test it like that.
- *Only a few labels are positive. What do you change?* Use [a stratified split](#how-do-you-keep-the-class-shares-equal-in-both-parts-of-a-split), which cuts each class separately.

**Mock interview:**

**Interviewer:** Split this set of labeled messages for me. A quarter for testing.

**Candidate:** Can two messages come from the same sender? And do they span a long time?

**Interviewer:** Ignore both for now.

**Candidate:** I pair each text with its label, shuffle the pairs with a fixed seed, and cut. With eight messages, two go to the test part.

**Interviewer:** Why not shuffle the two lists with the same seed?

**Candidate:** It can work, but it is fragile. If someone changes one of the two calls, the labels no longer belong to the texts. No error appears, and the model just looks bad.

**Interviewer:** How do you test your function?

**Candidate:** I make features that contain their own label, such as "spam-3". After the split, each pair must still match, the two parts together must contain each row once, and a second call must give the same result.

**Interviewer:** Now the senders matter: some sent hundreds of messages.

**Candidate:** Then I shuffle and split the senders, and each message follows its sender. The test part may not be exactly a quarter of the messages, but no sender is on both sides.

## How do you keep the class shares equal in both parts of a split?
<!-- id: dc-stratified-split | related: dc-train-test-split, dc-k-fold, ml-stratified-cv, ml-class-imbalance -->

**Task:** Only 4 of 80 rows are positive. Split the row numbers so that train and test have the same share of positives.

```python
def stratified_split(labels, test_share=0.25, seed=0):
    """Return the row numbers of the training part and the test part."""
    if not 0 < test_share < 1:
        raise ValueError("test_share must be between 0 and 1")
    rng = random.Random(seed)
    rows_of = {}
    for row, label in enumerate(labels):
        rows_of.setdefault(label, []).append(row)
    train, test = [], []
    for rows in rows_of.values():
        rng.shuffle(rows)
        cut = round(len(rows) * test_share)
        test += rows[:cut]
        train += rows[cut:]
    rng.shuffle(train)
    rng.shuffle(test)
    return train, test
```

```pycon
>>> labels = [1] * 4 + [0] * 76
>>> train, test = stratified_split(labels)
>>> len(train), len(test)
(60, 20)
>>> sum(labels[row] for row in train), sum(labels[row] for row in test)
(3, 1)
```

**How it works:** Collect the row numbers per class, then shuffle and cut each class on its own with the same share. The final shuffles matter: without them, each part would be ordered by class, and training in small batches would see one class at a time. O(n).

**Edge cases:**
- With a share of 0.25, a class with one or two rows gets no test row, since `round(0.25)` and `round(0.5)` are both 0. Merge or report such classes.
- Each class is rounded separately. With many small classes, the size of the test part can be off by several rows.
- A numeric target has no classes. Cut it into a few bins by value and stratify on the bins.

**Follow-ups:**
- *How often does a plain random split go wrong here?* A test part of 20 rows has no positive at all in 31% of the splits: `comb(76, 20) / comb(80, 20)`.
- *Rows belong to customers. Can you have both?* Only roughly. Keep each customer on one side first, then choose the assignment whose class shares are closest.
- *Should you make the test part 50/50?* No. Precision and accuracy would then belong to a mix that never occurs in use. Balance the training part, if at all.

**Mock interview:**

**Interviewer:** 80 machines, 4 of them failed. Make a test set of 20.

**Candidate:** A random split could leave the test set without a failure. The chance is about 31%. I would split failed and healthy machines separately: 1 of 4 and 19 of 76.

**Interviewer:** One failure in the test set. What can you measure with that?

**Candidate:** Very little: recall is either 0 or 1. The split is as fair as it can be, but the data is too small. I would use stratified cross-validation with four folds, so each failure is tested once.

**Interviewer:** Write the split.

**Candidate:** A dictionary from label to row numbers. For each label I shuffle the rows and cut off a quarter for the test part. In the end I shuffle both parts.

**Interviewer:** Why shuffle again?

**Candidate:** The rows are now ordered by class. A training loop that reads them in order would see all failures in one batch.

**Interviewer:** Is a stratified test set still a fair sample?

**Candidate:** Yes, its class shares equal those of the data. It only removes the luck of the draw. If the share of failures in the data is not the real one, for example because failures were collected on purpose, stratifying does not repair that.

## How do you rotate the held-out rows so that each is tested once?
<!-- id: dc-k-fold | related: dc-train-test-split, dc-stratified-split, ml-cross-validation, ml-data-splits -->

**Task:** For n rows, return k pairs of row numbers, so that each row is held out exactly once.

```python
import random


def k_fold(n, k, seed=None):
    """Return k pairs of row numbers: (train, held out)."""
    if not 2 <= k <= n:
        raise ValueError("k must be from 2 to n")
    order = list(range(n))
    if seed is not None:
        random.Random(seed).shuffle(order)
    folds = []
    for fold in range(k):
        train = [row for place, row in enumerate(order) if place % k != fold]
        folds.append((train, order[fold::k]))
    return folds
```

```pycon
>>> for train, held_out in k_fold(8, 3):
...     print(held_out, train)
[0, 3, 6] [1, 2, 4, 5, 7]
[1, 4, 7] [0, 2, 3, 5, 6]
[2, 5] [0, 1, 3, 4, 6, 7]
>>> [held_out for _, held_out in k_fold(8, 3, seed=1)]
[[3, 5, 4], [6, 7, 2], [1, 0]]
```

**How it works:** Deal the rows like cards to k players: `order[fold::k]` starts at position `fold` and takes each k-th row. This spreads any remainder by itself, so fold sizes differ by at most one. The training part is everything else.

**Edge cases:**
- k = 1 leaves nothing to train on, and k > n leaves empty folds. Both raise an error.
- Dealing without a seed keeps a fixed pattern. If the file repeats in cycles, such as three rows per patient with k = 3, each fold gets one kind of row. Pass a seed to shuffle.

**Follow-ups:**
- *Which k is usual?* 5 and 10 are common. More folds mean more training data in each run, and more runs to pay for.
- *What belongs inside the loop?* Everything that learns from data: scaling, filling gaps, feature selection, and the model. Fitting any of it on all rows leaks the held-out rows.
- *Does this work for time series?* No, because it trains on the future. Use growing windows: train on months 1 to 3 and test on month 4, then train on 1 to 4 and test on 5.

**Mock interview:**

**Interviewer:** I have 8 rows and want 3 folds.

**Candidate:** Then the folds cannot be equal: 3, 3 and 2 rows. Should the rows be shuffled?

**Interviewer:** Make it optional.

**Candidate:** I build a list of row numbers and shuffle it if a seed is given. Fold 0 takes positions 0, 3, 6, fold 1 takes 1, 4, 7, and fold 2 takes 2 and 5.

**Interviewer:** What would you assert in a test?

**Candidate:** Joining all held-out parts gives each row exactly once. Within a fold, held-out and training rows do not overlap and make up all rows. The sizes differ by at most one.

**Interviewer:** The five scores are 0.84, 0.82, 0.85, 0.83 and 0.61. What do you report?

**Candidate:** The mean is 0.79, but the last fold needs a look first. It could hold one difficult group or bad labels. I would report the mean together with all five values.

**Interviewer:** I tried 40 settings and report the best mean. Is that honest?

**Candidate:** It is too optimistic, since the winner was partly lucky on these folds. I keep a test set that played no part in the choice, and report that score.

## How do you score a yes/no classifier?
<!-- id: dc-precision-recall-f1 | related: dc-confusion-matrix, dc-precision-at-k, dc-auc, ml-precision-recall -->

**Task:** Score a yes/no classifier from two lists of 0 and 1.

```python
from collections import Counter


def ratio(part, whole):
    return part / whole if whole else 0.0


def precision_recall_f1(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("the lists must have the same length")
    cells = Counter(zip(actual, predicted))
    hits, false_alarms, misses = cells[1, 1], cells[0, 1], cells[1, 0]
    return (ratio(hits, hits + false_alarms),
            ratio(hits, hits + misses),
            ratio(2 * hits, 2 * hits + false_alarms + misses))
```

```pycon
>>> actual    = [1, 0, 1, 0, 0, 1, 0, 1]
>>> predicted = [1, 1, 1, 0, 0, 0, 1, 1]
>>> [round(score, 3) for score in precision_recall_f1(actual, predicted)]
[0.6, 0.75, 0.667]
```

**How it works:** Count the four kinds of (actual, predicted) pairs. Three of them matter here:

| Pair | Name | In the example |
| --- | --- | --- |
| (1, 1) | true positive, a hit | 3 |
| (0, 1) | false positive, a false alarm | 2 |
| (1, 0) | false negative, a miss | 1 |

Precision is about the alarms: 3 of 5 were justified, 0.6. Recall is about the real cases: 3 of 4 were found, 0.75. F1 is their harmonic mean, which simplifies to 2 * 3 / (2 * 3 + 2 + 1) = 0.667.

**Edge cases:**
- A model without any alarm has precision 0 / 0. `ratio` returns 0 for that. It is a choice, so write it down.
- Labels stored as strings, such as "1", match none of the pairs, and all scores become 0. Check the label values first.

**Follow-ups:**
- *Why not the ordinary average of precision and recall?* A model that flags everything has recall 1. With 2% positives its precision is 0.02, and the ordinary average is a flattering 0.51. F1 is 0.04.
- *What if misses cost more than false alarms?* Use F-beta with beta above 1, or fix the recall you need and maximize precision.
- *Do you have to retrain to change the balance?* No. Move the decision threshold and compute both again on validation data.

**Mock interview:**

**Interviewer:** A smoke detector model gave alarms on 5 of 8 recordings. 4 recordings had a real fire. Score it.

**Candidate:** I need the overlap. How many of the 5 alarms were real fires?

**Interviewer:** 3.

**Candidate:** Then precision is 3 of 5, and recall is 3 of 4. One fire was missed and two alarms were false.

**Interviewer:** Write that for any two lists.

**Candidate:** I count pairs with a `Counter`. The denominators are all alarms for precision and all fires for recall. If one is 0, I return 0 and document it.

**Interviewer:** Which of the two matters for a smoke detector?

**Candidate:** Recall first, because a missed fire can cost lives. But precision is not free to fall: people switch off a detector that cries wolf. I would set the recall we need and get the best precision for it.

**Interviewer:** A colleague reports 99.9% accuracy instead.

**Candidate:** Fires are rare, so a detector that never sounds would reach about that. Accuracy counts all the quiet recordings. Precision and recall do not, which is why I prefer them here.

## Which classes does a classifier mix up?
<!-- id: dc-confusion-matrix | related: dc-precision-recall-f1, dc-bug-class-accuracy, dc-analyze-table, ml-precision-recall -->

**Task:** A camera sorts waste into glass, paper and plastic. Build the confusion matrix, and compute accuracy, the scores of each class and macro F1 from it.

```python
def confusion_table(actual, predicted):
    """Return {true class: {predicted class: count}} with every class in both
    places."""
    if len(actual) != len(predicted):
        raise ValueError("the lists must have the same length")
    classes = sorted({*actual, *predicted})
    cells = Counter(zip(actual, predicted))
    return {true: {guess: cells[true, guess] for guess in classes}
            for true in classes}


def table_accuracy(table):
    everything = sum(sum(row.values()) for row in table.values())
    return ratio(sum(table[c][c] for c in table), everything)


def class_scores(table):
    """Return {class: (precision, recall, F1)}."""
    scores = {}
    for c in table:
        hits = table[c][c]
        truly_c = sum(table[c].values())
        called_c = sum(row[c] for row in table.values())
        scores[c] = (ratio(hits, called_c), ratio(hits, truly_c),
                     ratio(2 * hits, called_c + truly_c))
    return scores


def macro_f1(scores):
    return ratio(sum(f1 for _, _, f1 in scores.values()), len(scores))
```

```pycon
>>> actual    = ["paper", "paper", "glass", "plastic", "paper", "glass", "plastic", "paper"]
>>> predicted = ["paper", "paper", "glass", "paper", "plastic", "glass", "paper", "paper"]
>>> table = confusion_table(actual, predicted)
>>> for true, row in table.items():
...     print(f"{true:8}", row)
glass    {'glass': 2, 'paper': 0, 'plastic': 0}
paper    {'glass': 0, 'paper': 3, 'plastic': 1}
plastic  {'glass': 0, 'paper': 2, 'plastic': 0}
>>> table_accuracy(table)
0.625
>>> scores = class_scores(table)
>>> {c: round(f1, 3) for c, (_, _, f1) in scores.items()}
{'glass': 1.0, 'paper': 0.667, 'plastic': 0.0}
>>> round(macro_f1(scores), 3)
0.556
```

**How it works:** Each outer key is a true class, each inner key a predicted one. To score a class, treat it as "yes" and all others as "no". Its recall divides the hit count by the total of its own row. Its precision divides the same count by the total of its column. Macro F1 averages the class scores without weights.

**What the result says:** Glass is perfect. Both plastic items were called paper, so plastic has a score of 0. Accuracy is 0.625, but macro F1 is 0.556, since a failed class costs a full third, however few items it has.

**Edge cases:**
- Take the classes from both lists. A class that only the model uses still needs a column.
- Some tools put predictions in the rows. Label the axes in every table you show.

**Follow-ups:**
- *What do the weighted and the micro average do?* Weighted F1 counts each class by its number of true items. Micro F1 pools all decisions. If each item has exactly one label and all classes count, it equals accuracy.
- *How do you use the matrix to improve the model?* Look for the largest count outside the diagonal. Here plastic becomes paper, so collect images of exactly that pair.

**Mock interview:**

**Interviewer:** The waste sorter gets 5 of 8 items right. How good is it?

**Candidate:** It depends on where the 3 errors are. I would build a table with the true class per row and the predicted class per column.

**Interviewer:** Describe what you find.

**Candidate:** Glass: 2 of 2. Paper: 3 of 4, and one went to plastic. Plastic: 0 of 2, both went to paper. So the model does not separate paper from plastic.

**Interviewer:** Compute precision and recall for paper.

**Candidate:** Recall is 3 of the 4 paper items, 0.75. For precision I look at everything called paper: 3 correct and 2 plastic items, so 3 of 5, 0.6.

**Interviewer:** Which single number would you track?

**Candidate:** If each class matters equally, macro F1: 0.556. It shows the failure on plastic more clearly than the accuracy of 0.625. If one kind of error is especially expensive, I would track that cell of the table.

**Interviewer:** The new model has a macro F1 of 0.60. Is it better?

**Candidate:** With eight items I cannot tell. One more correct plastic item changes the score by a lot. I need a larger test set, and I would compare both models on the same items.

## Why does this accuracy per class look too good?
<!-- id: dc-bug-class-accuracy | related: dc-confusion-matrix, dc-precision-recall-f1, dc-bug-softmax, dc-bug-rolling-feature -->

**Task:** For each true class, this function should return the share of its items that were recognized. The report shows 100% for a class that the model mostly misses. Find every bug.

<!-- buggy -->
```python
def accuracy_by_class(actual, predicted):
    seen, right = {}, {}
    for truth, guess in zip(actual, predicted):
        seen[guess] = seen.get(guess, 0) + 1
        if truth == guess:
            right[truth] = right.get(truth, 0) + 1
    return {name: right[name] / seen[name] for name in right}
```

<details>
<summary>Answer</summary>

**Bugs:**
1. `seen` counts the predicted class. The result is the share of correct calls per predicted class, which is precision. The task asks for the share per true class, which is recall.
2. The result only has classes from `right`. A class that was never recognized is missing from the report, although it is the most important line.
3. `zip` drops the end of the longer list without an error.

**How to show it:** Sort eight fruits. The model calls almost everything ripe:

<!-- buggy -->
```pycon
>>> actual = ["ripe"] * 4 + ["green"] * 3 + ["rotten"]
>>> predicted = ["ripe"] * 6 + ["green"] + ["ripe"]
>>> {name: round(share, 2) for name, share in accuracy_by_class(actual, predicted).items()}
{'ripe': 0.57, 'green': 1.0}
```

All four ripe fruits were recognized, but only one of three green ones, and the rotten one was missed. The report says nearly the opposite. The fixed code:

```python
def accuracy_by_class_fixed(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("the lists must have the same length")
    seen, right = {}, {}
    for truth, guess in zip(actual, predicted):
        seen[truth] = seen.get(truth, 0) + 1
        right[truth] = right.get(truth, 0) + (truth == guess)
    return {name: right[name] / seen[name] for name in seen}
```

```pycon
>>> actual = ["ripe"] * 4 + ["green"] * 3 + ["rotten"]
>>> predicted = ["ripe"] * 6 + ["green"] + ["ripe"]
>>> fixed = accuracy_by_class_fixed(actual, predicted)
>>> {name: round(share, 2) for name, share in fixed.items()}
{'ripe': 1.0, 'green': 0.33, 'rotten': 0.0}
```

**Follow-ups:**
- *Which check needs no reference solution?* The shares, weighted by the size of each true class, must give the overall accuracy. Here (4 * 1 + 3 * 0.33 + 1 * 0) / 8 is 5 of 8.
- *Why did the first tests pass?* If each class has as many predicted as true items, and at least one hit, both versions agree.
- *What is the plain average of the fixed shares called?* Balanced accuracy, or macro recall. Here it is 0.44 against an accuracy of 0.625.

**Mock interview:**

**Interviewer:** The report says 100% for green fruit. The growers say that we miss most of it.

**Candidate:** Both can be true if the report measures something else. How many green fruits did the model call green, and how many are there?

**Interviewer:** One of three.

**Candidate:** The function divides that one by `seen["green"]`, and `seen` is filled with the guess. The model said green once and was right, so it prints 1 of 1. For the growers' question the divisor must be the three real ones.

**Interviewer:** I changed the key to `truth`. Now I get ripe 1.0 and green 0.33. Good?

**Candidate:** Where is the rotten class? It was never recognized, so it has no entry in `right`, and the last line only goes through `right`. A class with 0% should be the first thing we see.

**Interviewer:** How would you have found that without me?

**Candidate:** I compare the classes in the report with the classes in the labels. Then I check the weighted sum: the shares times the class sizes must add up to the number of correct items, 5.

**Interviewer:** Was the first number useless, then?

**Candidate:** No, it is precision under the wrong name. It tells how far to trust the model when it says "ripe": 57%. I would show both, with clear titles.

</details>

## How do you check whether predicted probabilities can be trusted?
<!-- id: dc-calibration | related: dc-softmax, dc-auc, ml-logistic-regression -->

**Task:** A model says "80% chance of rain". It should rain on 80% of such days. Compare the predicted and the real shares per bin, and compute the expected calibration error (ECE).

```python
def calibration_table(labels, chances, bins=5):
    """Per filled bin: rows, mean predicted chance, share of positives."""
    if not labels or len(labels) != len(chances):
        raise ValueError("need two non-empty lists of equal length")
    if not all(0 <= chance <= 1 for chance in chances):
        raise ValueError("chances must be from 0 to 1")
    cells = [[] for _ in range(bins)]
    for label, chance in zip(labels, chances):
        cells[min(int(chance * bins), bins - 1)].append((chance, label))
    return [(len(cell), sum(c for c, _ in cell) / len(cell),
             sum(y for _, y in cell) / len(cell)) for cell in cells if cell]


def calibration_error(labels, chances, bins=5):
    table = calibration_table(labels, chances, bins)
    rows = sum(size for size, _, _ in table)
    return sum(size * abs(said - real) for size, said, real in table) / rows
```

```pycon
>>> chances = [0.1, 0.1, 0.1, 0.1, 0.5, 0.5, 0.9, 0.9, 0.9, 0.9]
>>> rain    = [0,   0,   1,   0,   1,   0,   1,   0,   1,   0]
>>> for size, said, real in calibration_table(rain, chances):
...     print(size, round(said, 2), round(real, 2))
4 0.1 0.25
2 0.5 0.5
4 0.9 0.5
>>> round(calibration_error(rain, chances), 3)
0.22
```

**How it works:** Put each prediction into a bin by its value. In each bin, compare the mean prediction with the real share of positives. The ECE is the average gap, weighted by the number of rows. Here it is (4 * 0.15 + 2 * 0 + 4 * 0.4) / 10 = 0.22. O(n).

**What the result says:** When the model says 90%, it rains half of the time. When it says 10%, it rains in one case of four. The model is too sure on both sides.

**Edge cases:**
- Raw scores are not chances. A value such as 1.5 or -0.3 would land in the last or a wrong bin, so the function rejects it.
- A chance of exactly 1.0 would get a bin past the end. `min` puts it into the last one.
- Bins with a few rows have a noisy share. Show the sizes, or use bins with the same number of rows.
- The ECE depends on the number of bins. Compare models only with the same bins and the same data.

**Follow-ups:**
- *Is a model with an ECE of 0 a good model?* Not necessarily. Always predicting the average rate is perfectly calibrated and tells nothing about single days. Report AUC or log loss as well.
- *How do you repair a model that is too sure?* Fit a small correction on held-out data: Platt scaling, isotonic regression, or one temperature for a neural network. For a yes/no model, all three keep the order of the predictions, apart from ties.
- *What is the Brier score?* The mean of (chance - label)². It rewards calibration and separation in one number and needs no bins.

**Mock interview:**

**Interviewer:** The rain model has a good AUC. Can I show its percentages to users?

**Candidate:** AUC only looks at the order. I would check the calibration first: among days with 90%, how often did it rain?

**Interviewer:** You have ten days of data.

**Candidate:** Of the four days with 90%, two had rain. Of the four with 10%, one. At 50% it was one of two. The weighted gap is 0.22, so the model is too sure.

**Interviewer:** From four days?

**Candidate:** That is a hint, not a proof. If 90% were right, two or fewer rainy days out of four would happen in about 5% of the cases. I would repeat this with at least a few hundred days.

**Interviewer:** Suppose it stays like this. Do we train a new model?

**Candidate:** Not at first. I would fit a correction on held-out days that maps the raw chance to the real share. The order of the days stays, so the AUC hardly changes, and the percentages become honest.

**Interviewer:** When does calibration not matter?

**Candidate:** When only the order is used, such as showing the ten best results. It matters as soon as the number enters a decision, for example a price or an expected cost.

## How far off are the predictions of a regression model?
<!-- id: dc-regression-metrics | related: dc-fit-line, dc-precision-recall-f1, stat-mean-vs-median -->

**Task:** Compare predicted and real delivery times with MAE, MSE and RMSE.

```python
import math


def regression_errors(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("need two non-empty lists of equal length")
    misses = [a - p for a, p in zip(actual, predicted)]
    mae = sum(abs(m) for m in misses) / len(misses)
    mse = sum(m * m for m in misses) / len(misses)
    return {"mae": mae, "mse": mse, "rmse": math.sqrt(mse)}
```

```pycon
>>> minutes = [30, 45, 25, 60]
>>> forecast = [34, 45, 22, 48]
>>> regression_errors(minutes, forecast)
{'mae': 4.75, 'mse': 42.25, 'rmse': 6.5}
```

**How it works:** The misses are -4, 0, 3 and 12 minutes. MAE is the average size, 19 / 4. MSE is the average square, 169 / 4. Its root, the RMSE, is in minutes again.

**Edge cases:**
- Without the absolute value, misses in opposite directions cancel. That average is the bias. It is useful, but it is not the size of the error.
- MSE is in squared minutes. Do not compare it with MAE.
- An empty list has no average error: raise an error.

**Follow-ups:**
- *What does the distance between RMSE and MAE tell you?* If all misses have the same size, both are equal. RMSE is never smaller. Here 6.5 against 4.75 points to one large miss: 12 minutes gives 144 of the 169.
- *Which one do you train on?* Squared error leads to predictions of the mean, absolute error to the median. For skewed delivery times these can differ by minutes.
- *Can you say the error in percent?* MAPE does that, but it explodes when real values are near 0.

**Mock interview:**

**Interviewer:** Our delivery forecast was off by -4, 0, 3 and 12 minutes. Summarize that in one number.

**Candidate:** The mean absolute error is 4.75 minutes. That is easy to explain: on average we are off by almost five minutes.

**Interviewer:** Someone else says 6.5.

**Candidate:** That is the RMSE. It squares the misses first, so the 12 minutes count much more. Both are correct and answer different questions.

**Interviewer:** Which one should we optimize?

**Candidate:** Is one delivery that is 12 minutes late worse than four that are 3 minutes late?

**Interviewer:** Much worse. Customers complain only about long delays.

**Candidate:** Then squared errors fit better. I would also report the share of deliveries that are more than 10 minutes late, since that is what customers feel. And too late may cost more than too early, which neither metric shows.

**Interviewer:** Is 6.5 good?

**Candidate:** Not a question I can answer alone from that number. I would compute the RMSE of a simple rule, such as the average time per distance band. If the model does not beat it clearly, it is not worth running.
