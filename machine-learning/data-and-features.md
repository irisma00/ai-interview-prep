# Data and features

## Which models need scaled features?
<!-- id: ml-feature-scaling | related: ml-data-leakage, ml-gradient-descent, ml-pca, ml-batch-norm -->

Units are arbitrary: the same length is 2 in meters and 2,000 in millimeters. Many algorithms only see the numbers, so the choice of unit would decide how much a feature counts. Scaling, also called data normalization, removes that effect. Standardization computes $(x - \mu) / \sigma$, which gives mean 0 and standard deviation 1. Min-max scaling computes $(x - \min) / (\max - \min)$, which gives the range 0 to 1.

| What the model relies on | Examples | Scale? |
| --- | --- | --- |
| Distances | k-nearest neighbors, k-means, SVM with an RBF kernel | Yes |
| Variance | PCA | Yes, if the units differ |
| A penalty on weights | Lasso, ridge | Yes |
| Gradient steps | Neural networks | Yes |
| The order of values in one column | Single trees, forests, boosted trees | No |

**Example:** You search for a used car similar to one with a 1.2 liter engine and 60,000 km. Car A has 3.0 liters and 61,000 km. Car B has 1.2 liters and 63,000 km. On raw numbers, A is closer: a distance of about 1,000 against 3,000. Now divide by the standard deviations, 0.5 liters and 40,000 km. A is at distance 3.6 and B at 0.075, so B is the match, as a buyer would expect.

**Mock interview:**

**Interviewer:** You convert mileage from kilometers to miles and retrain a random forest. What changes?

**Candidate:** In practice, nothing. A tree asks whether a value is above a cut point. The order of the cars is the same, so the same splits exist with converted cut points.

**Interviewer:** And a ridge regression without scaling?

**Candidate:** That changes. In miles the numbers are smaller, so the weight must be larger to have the same effect, and a larger weight pays a higher penalty. The unit would affect the fit.

**Interviewer:** One car has a typing error: 9,000,000 km. Which scaling suffers more?

**Candidate:** Min-max. That car becomes 1 and all others land very close to 0. Standardization suffers as well, because the error inflates the standard deviation. I would fix the value, or use the median and the interquartile range.

**Interviewer:** The model is live and one new car arrives. How do you scale it?

**Candidate:** With the mean and standard deviation I stored at training time. One car has no useful mean of its own. I save the scaler together with the model, so they cannot get out of step.

**Interviewer:** Do you scale columns that hold only 0 and 1?

**Candidate:** Usually I leave them. They already have a small range, and they are easier to read.

## When do you use label encoding, and when one-hot encoding?
<!-- id: ml-categorical-encoding | related: ml-feature-scaling, ml-data-leakage, stat-correlated-features -->

Label encoding gives each category an integer. One-hot encoding gives each category its own 0 or 1 column. Use integers when the order is real, such as small, medium, large. Use one-hot when there is no order and the number of categories is modest, because integers would tell a linear model that category 3 is "more" than category 1.

| | Integer codes | One-hot |
| --- | --- | --- |
| Best for | Ordered categories, many tree models | Unordered categories with few values |
| Columns | 1 | One per category |
| Risk | A false order | Very wide, sparse data |

**Example:** Shirt size S, M, L becomes 0, 1, 2. Color red, green, blue becomes `[1,0,0]`, `[0,1,0]`, `[0,0,1]`.

**Follow-ups:**

- *"What if there are 50,000 categories, such as postal codes?"* Use target encoding, hashing, or a learned embedding. Fit target encoding inside each training fold, because it uses the label and can leak.
- *"Why drop one one-hot column?"* In a linear model with an intercept, the columns always sum to 1, so one is redundant. Dropping it removes perfect multicollinearity. With an L2 penalty it matters less.
- *"What about a category that first appears at prediction time?"* Map it to an "unknown" category or to all zeros. Decide this before deployment.

## What is data augmentation?
<!-- id: ml-data-augmentation | related: ml-reduce-overfitting, ml-class-imbalance, ml-translation-invariance -->

Data augmentation makes new training examples by changing existing ones in ways that keep the label correct. It acts as a regularizer and teaches the model which changes to ignore.

- **Images:** flips, crops, rotations, color changes, blur, random erasing, mixing two images.
- **Text:** translation to another language and back, word replacement, paraphrases.
- **Audio:** background noise, time shifts, speed changes.

**Example:** A mirrored photo of a cat is still a cat, so a horizontal flip is safe. A mirrored "b" becomes a "d", so the same flip is wrong for reading letters.

**Follow-ups:**

- *"Do you augment the validation set?"* No. It should look like real inputs. Averaging predictions over several augmented copies of a test input is a separate technique, called test-time augmentation.
- *"What if the target is a box and not a class?"* The target must change with the image. If you flip the image, flip the box coordinates too.

## What features can you build from text?
<!-- id: ml-text-features | related: nlp-tfidf, nlp-embeddings, ml-logistic-regression -->

Models need numbers, so each text must become a vector. There are three common levels. They differ in what they can tell apart.

| Representation | One text becomes | Can tell apart | Cannot see |
| --- | --- | --- | --- |
| Word counts (bag of words) | A long vector with one slot per vocabulary word | Which words occur, and how often | Order, synonyms |
| TF-IDF | The same slots, with rare words weighted up | Typical words from filler | Order, synonyms |
| Embedding | A few hundred learned numbers | Meaning, even in different words | Exact codes and rare names, often |

Begin with TF-IDF and a linear classifier. It is fast, easy to inspect, and hard to beat when single words decide the label.

**Example:** "good, not bad" and "bad, not good" have the same word counts, so their cosine similarity is 1, although the opinions are opposite. Use word pairs instead: "good not" and "not bad" against "bad not" and "not good". No pair is shared, so the similarity is 0.

For TF-IDF, take 1,000 recipes. "Salt" is in 800 and "saffron" in 5. With $\ln(N / \text{df})$, salt gets a weight of 0.22 and saffron gets 5.30.

**Mock interview:**

**Interviewer:** You want to predict the cuisine of a recipe from its text. What is your first model?

**Candidate:** TF-IDF on single words and word pairs, then logistic regression. Ingredients say a lot about the cuisine, so I expect it to do well. I can also read the top words of each cuisine to check it.

**Interviewer:** Word pairs make the vocabulary explode. How do you control that?

**Candidate:** I drop pairs that appear in fewer than, say, 5 recipes and cap the total number. The vectors are stored in sparse form, so the zeros cost no memory.

**Interviewer:** Now users search for "something light for a hot day". Does TF-IDF still work?

**Candidate:** Poorly. A cold cucumber soup may contain none of those words. I would embed the query and the recipes and return the nearest ones.

**Interviewer:** Would you then drop TF-IDF?

**Candidate:** No. For a search like "ras el hanout", an exact word match is very reliable. I would combine both rankings and measure on real queries.

**Interviewer:** A word at prediction time was not in the training vocabulary. What happens?

**Candidate:** TF-IDF ignores it. Most embedding models split it into known smaller pieces, so they still get some signal.
