# Ranking metrics

Score an order: search results, recommendations, or items sorted by a model. Code: [`ranking_metrics.py`](ranking_metrics.py).

## How do you score the first k search results?
<!-- id: dc-precision-at-k | related: dc-ndcg, dc-precision-recall-f1, dc-auc -->

**Task:** A search returns a ranked list. You know which documents are relevant. Compute precision, recall and the reciprocal rank.

```python
def precision_at_k(ranked, relevant, k):
    if k < 1:
        raise ValueError("k must be at least 1")
    return sum(item in relevant for item in ranked[:k]) / k


def recall_at_k(ranked, relevant, k):
    if k < 1:
        raise ValueError("k must be at least 1")
    if not relevant:
        raise ValueError("no relevant items, so recall is undefined")
    return sum(item in relevant for item in ranked[:k]) / len(relevant)


def reciprocal_rank(ranked, relevant):
    """1 / position of the first relevant item, 0 if there is none."""
    for place, item in enumerate(ranked, start=1):
        if item in relevant:
            return 1 / place
    return 0.0
```

```pycon
>>> ranked, relevant = ["d4", "d1", "d7", "d2", "d9"], {"d1", "d2", "d3"}
>>> precision_at_k(ranked, relevant, 4), round(recall_at_k(ranked, relevant, 4), 3)
(0.5, 0.667)
>>> reciprocal_rank(ranked, relevant)
0.5
```

**How it works:** Both scores count the relevant items among the first k. Precision divides by the k places shown, recall by all relevant items. The reciprocal rank only looks at the first hit. Its mean over many queries is the MRR. With a set, each lookup is O(1), so a query costs O(k).

**Edge cases:**
- Fewer than k results: this version still divides by k, so empty places count as misses. Others divide by the number of results. Say which one you use.
- A query without relevant documents: precision is always 0 and recall is undefined. Most evaluations leave such queries out and report how many there are.
- The same document twice in the ranking is counted twice. Remove repeats first.

**Follow-ups:**
- *Three relevant documents, k = 10. What is the best possible precision?* 0.3. So precision at 10 cannot be compared between queries with different numbers of relevant documents.
- *When is MRR the right choice?* When the user needs one good answer, such as a fact or a known page.
- *Which score fits the search step of a RAG system?* Recall at k, with k as the number of passages that go into the prompt. A passage that was not found cannot help.

**Mock interview:**

**Interviewer:** Our search returned d4, d1, d7, d2, d9. Relevant are d1, d2 and d3. How good is it?

**Candidate:** How many results does a user see without scrolling?

**Interviewer:** Four.

**Candidate:** Then I cut at four. d1 and d2 are in there, so precision is 2 of 4 and recall is 2 of 3. The first hit is at place 2, so the reciprocal rank is 0.5.

**Interviewer:** Swap d4 and d1. What changes?

**Candidate:** Precision and recall at 4 stay the same, because they ignore the order within the first four. The reciprocal rank rises to 1.

**Interviewer:** You have 200 queries. How do you combine them?

**Candidate:** I compute the scores per query and average, so each query counts the same. I also look at the queries with a score of 0, since they show what is broken.

**Interviewer:** Where do the relevance labels come from?

**Candidate:** People judge the results. Usually only documents that some system returned are judged, so a new system can find good documents without a label. They count as misses, and the new system looks worse than it is. I would report the share of unjudged documents next to the score.

## How do you score a ranking with graded relevance?
<!-- id: dc-ndcg | related: dc-precision-at-k, dc-auc, dc-spearman -->

**Task:** Each document has a grade from 0 (useless) to 3 (perfect). Compute the NDCG of a ranking at k.

```python
import math


def dcg(grades):
    return sum(grade / math.log2(place + 1)
               for place, grade in enumerate(grades, start=1))


def ndcg(ranked, grade_of, k):
    """grade_of maps each judged item to its grade."""
    if k < 1:
        raise ValueError("k must be at least 1")
    top = ranked[:k]
    if len(set(top)) < len(top):
        raise ValueError("an item is ranked twice")
    found = [grade_of.get(item, 0) for item in top]
    best = sorted(grade_of.values(), reverse=True)[:k]
    return dcg(found) / dcg(best) if any(best) else 0.0
```

```pycon
>>> grade_of = {"a": 3, "b": 0, "c": 2, "d": 1, "e": 2}
>>> round(ndcg(["a", "b", "c", "d"], grade_of, 4), 3)
0.778
>>> ndcg(["a", "c", "e", "d"], grade_of, 4)
1.0
```

**How it works:** Each grade is divided by log2(place + 1): 1 for the first place, 1.58 for the second, 2 for the third. Good documents count less the later they come. The sum is the DCG. Dividing by the DCG of the best possible ranking gives a number from 0 to 1. O(k) for the ranking, plus the sort of the grades.

In the example the grades 3, 0, 2, 1 give 3 + 0 + 1 + 0.431 = 4.431. The best order 3, 2, 2, 1 gives 5.693.

**Edge cases:**
- The best ranking uses all judged documents, not only the ones that were returned. Otherwise a system that misses the good documents can still score 1.
- If no document has a grade above 0, the best DCG is 0. This version returns 0. Leaving the query out is also common.
- Documents without a grade count as 0.
- A repeated document would earn its grade twice, and the score could exceed 1. This version raises an error.

**Follow-ups:**
- *Some code uses 2^grade - 1. Why?* It makes perfect documents count much more: 7 against 3 for grades 3 and 2. The two versions give different numbers, so name the one you use.
- *Why a logarithm?* It is a convention: it falls quickly at first and slowly later, roughly as attention does.
- *Can you train on NDCG directly?* Not by gradient descent, because it changes only when two documents swap places. LambdaMART weights pairs by the change in NDCG that a swap would cause.

**Mock interview:**

**Interviewer:** We have grades from 0 to 3. Precision throws that away. What do you use?

**Candidate:** NDCG. It uses the grades and also the order.

**Interviewer:** Compute it for the grades 3, 0, 2, 1.

**Candidate:** I divide by the log of place plus one: 3 / 1, 0, 2 / 2, and 1 / 2.32. The sum is 4.43. Are there other documents with a grade?

**Interviewer:** One more with grade 2, which we did not return.

**Candidate:** Then the best four are 3, 2, 2, 1, with 5.69. The NDCG is 0.778. If I had sorted only the returned grades, I would have got 0.93 and hidden the missing document.

**Interviewer:** Which swap would help most?

**Candidate:** Replacing the useless document at place 2 with the missing one of grade 2. That adds 2 / 1.585, about 1.26, and brings the DCG to the best value.

**Interviewer:** System A has 0.71 and system B 0.72 on 50 queries. Launch B?

**Candidate:** Not on that alone. I would compare the two per query, and use a paired test or a bootstrap over queries. A gap of 0.01 on 50 queries is often noise.

## How well do scores rank the positives above the negatives?
<!-- id: dc-auc | related: dc-precision-at-k, dc-precision-recall-f1, dc-calibration, ml-roc-auc, ml-precision-recall -->

**Task:** Given labels and scores, compute the ROC AUC, first simply and then fast.

```python
def scores_by_label(actual, scores):
    if len(actual) != len(scores):
        raise ValueError("actual and scores must have the same length")
    positives = [s for label, s in zip(actual, scores) if label == 1]
    negatives = [s for label, s in zip(actual, scores) if label != 1]
    if not positives or not negatives:
        raise ValueError("AUC needs both classes")
    return positives, negatives


def auc(actual, scores):
    positives, negatives = scores_by_label(actual, scores)
    points = sum((p > n) + 0.5 * (p == n)
                 for p in positives for n in negatives)
    return points / (len(positives) * len(negatives))
```

```pycon
>>> clicked = [1, 0, 1, 0, 0, 0]
>>> scores = [0.9, 0.7, 0.5, 0.5, 0.3, 0.2]
>>> auc(clicked, scores)
0.8125
```

**How it works:** No curve is needed. The area equals the probability that a random positive scores higher than a random negative, where a tie is worth one half. Here 0.9 beats all four negatives. 0.5 beats two, ties with one and loses to one: 2.5 points. In total 6.5 of 8 points, or 0.8125.

**Edge cases:**
- Labels and scores of different length: raise an error. `zip` would drop the rest and return a normal-looking number.
- Only one class in the labels: there are no pairs, so the AUC does not exist.
- Rounded or 0/1 scores create many ties, and the AUC moves toward 0.5.

**Follow-ups:**
- *What does the double loop cost?* One step per pair: 10,000 positives and 990,000 negatives make 9.9 billion pairs. Sort the negatives instead, and find the rank of each positive among them by binary search. That is O(n log n):

```python
from bisect import bisect_left, bisect_right


def auc_by_rank(actual, scores):
    positives, negatives = scores_by_label(actual, scores)
    negatives.sort()
    points = 0.0
    for p in positives:
        below, up_to = bisect_left(negatives, p), bisect_right(negatives, p)
        # a tie adds 1 to up_to only: half a point
        points += (below + up_to) / 2
    return points / (len(positives) * len(negatives))
```

```pycon
>>> auc_by_rank(clicked, scores)
0.8125
```

- *What happens if you take the logarithm of all scores?* The AUC stays the same, because only the order counts. For the same reason, AUC does not tell you if the scores are good probabilities. For that, check [the calibration](model-evaluation.md#how-do-you-check-whether-predicted-probabilities-can-be-trusted).
- *When is a high AUC not enough?* When positives are rare. With 1 positive in 10,000, even a false positive rate of 1% means about 100 false alarms per real case. Look at precision as well.

**Mock interview:**

**Interviewer:** Compute an AUC for a click model.

**Candidate:** I use the ranking view: over all pairs of one clicked and one ignored item, how often does the clicked one have the higher score? Ties count half.

**Interviewer:** Clicked items have 0.9 and 0.5. The ignored ones have 0.7, 0.5, 0.3 and 0.2.

**Candidate:** 0.9 wins 4 of 4. 0.5 loses to 0.7, ties with 0.5 and beats the other two, so 2.5. That makes 6.5 of 8, about 0.81.

**Interviewer:** Production has a million items.

**Candidate:** Then I sort the ignored scores. For each clicked item, two binary searches tell me how many scores are below it and how many are equal. The average of the two positions is its number of points, with ties at half.

**Interviewer:** What input would you reject?

**Candidate:** Lists of different length, and labels with only one class. In both cases I raise an error, because any number I return would be misleading.

**Interviewer:** The AUC is 0.31.

**Candidate:** Worse than random guessing, which is suspicious. Most likely the sign of the score or the meaning of the label is reversed. Turning the scores around would give 0.69. I would find out where the reversal happens and not just flip the output.
