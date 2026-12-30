# AI Interview Prep

Interview questions and answers on LLMs, AI agents, AI engineering, machine learning, statistics, NLP and coding, with tested Python code and full mock interview transcripts.

[![Checks](https://github.com/irisma00/ai-interview-prep/actions/workflows/checks.yml/badge.svg)](https://github.com/irisma00/ai-interview-prep/actions/workflows/checks.yml)
[![License: GPL v3](https://img.shields.io/badge/license-GPLv3-blue)](LICENSE)
[![Pull requests welcome](https://img.shields.io/badge/pull_requests-welcome-46549a)](CONTRIBUTING.md)

[![The question page: groups on the left, a mock interview in the middle, notes on the right](page/screenshot.png)](https://irisma00.github.io/ai-interview-prep/page/)

For computer science students, from undergrad to PhD, who are preparing for internships and full-time jobs in AI, machine learning, data science and software engineering.

[Quick start](#quick-start) · [Where to start](#where-to-start) · [AI agents](#use-it-with-an-ai-agent) · [All questions](#questions) · [Contribute](#contribute) · [Credits](#credits) · [License](#license)

## Quick start

To read: open the [question page](https://irisma00.github.io/ai-interview-prep/page/), or clone the repo and open [page/index.html](page/index.html) in a browser. It shows the questions by group, hides the answers until you ask, and lets you mark questions done and write notes. Both stay in your browser. It has three color themes: Blush, White and Dark. Tables, formulas and code colors need an internet connection. You can also read everything here, from [All questions](#questions).

To run the code, with Python 3.10 or newer:

```
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

## Where to start

| Role | Start with |
| --- | --- |
| Software engineer | [Coding](#coding), [pattern guides](coding/guides) |
| Machine learning engineer | [Machine learning](#machine-learning), [coding](#coding), [LLM](#llm) |
| AI engineer, agent engineer | [LLM agents](#llm-agents), [LLM](#llm), [coding](#coding) |
| Data scientist | [Statistics](#statistics), [data coding](#data-coding), [machine learning](#machine-learning) |
| Research scientist | [Machine learning](#machine-learning), [statistics](#statistics), [data coding](#data-coding), [LLM](#llm) |

| Folder | What is in it |
| --- | --- |
| [coding](coding) | LeetCode problems by pattern: notes, Python solutions, tests |
| [coding/guides](coding/guides) | Arrays and strings, DFS and BFS, reference code for each pattern |
| [data-coding](data-coding) | Statistics, metrics and simulations in plain Python |
| [machine-learning](machine-learning) | Concepts from overfitting to computer vision |
| [statistics](statistics) | Probability, tests, regression |
| [nlp](nlp) | Text processing and classic NLP |
| [llm](llm) | Transformers and large language models |
| [llm-agents](llm-agents) | Tool calling, MCP, RAG, memory, multi-agent systems, evaluation, safety, system design |
| [prompts](prompts) | Prompts for adding questions, writing answers and transcripts, and running a mock interview |

## Use it with an AI agent

Open the repo in Claude Code or Codex. [AGENTS.md](AGENTS.md) tells them how it works. Ask for things like:

- "Interview me on graphs."
- "Solve problem 53 and write the transcript."
- "Add these questions I found: ..." with a link, a list or a screenshot.
- "Add this question, but keep it private." It goes to `my-questions/`, which git ignores, and shows only on your local page.

## Questions

<!-- index:start -->
362 questions, 296 with an answer, 171 with a mock interview. Questions marked ○ are blank: they have no answer yet.

### Coding

<details><summary>Arrays and hashing (12)</summary>

- [1. Two Sum](coding/arrays-and-hashing/0001-two-sum/README.md) (Easy)
- [13. Roman to Integer](coding/arrays-and-hashing/0013-roman-to-integer/README.md) (Easy)
- [14. Longest Common Prefix](coding/arrays-and-hashing/0014-longest-common-prefix/README.md) (Easy)
- [49. Group Anagrams](coding/arrays-and-hashing/0049-group-anagrams/README.md) (Medium)
- [128. Longest Consecutive Sequence](coding/arrays-and-hashing/0128-longest-consecutive-sequence/README.md) (Medium)
- [169. Majority Element](coding/arrays-and-hashing/0169-majority-element/README.md) (Easy)
- [217. Contains Duplicate](coding/arrays-and-hashing/0217-contains-duplicate/README.md) (Easy) ○
- [242. Valid Anagram](coding/arrays-and-hashing/0242-valid-anagram/README.md) (Easy)
- [268. Missing Number](coding/arrays-and-hashing/0268-missing-number/README.md) (Easy)
- [347. Top K Frequent Elements](coding/arrays-and-hashing/0347-top-k-frequent/README.md) (Medium) ○
- [349. Intersection of Two Arrays](coding/arrays-and-hashing/0349-intersection-of-arrays/README.md) (Easy) ○
- [1929. Concatenation of Array](coding/arrays-and-hashing/1929-concatenation-of-array/README.md) (Easy) ○

</details>

<details><summary>Backtracking (1)</summary>

- [17. Letter Combinations of a Phone Number](coding/backtracking/0017-letter-combinations/README.md) (Medium)

</details>

<details><summary>Binary search (3)</summary>

- [4. Median of Two Sorted Arrays](coding/binary-search/0004-median-of-two-sorted-arrays/README.md) (Hard)
- [35. Search Insert Position](coding/binary-search/0035-search-insert-position/README.md) (Easy) ○
- [410. Split Array Largest Sum](coding/binary-search/0410-split-array-largest-sum/README.md) (Hard) ○

</details>

<details><summary>Graphs (5)</summary>

- [200. Number of Islands](coding/graphs/0200-number-of-islands/README.md) (Medium)
- [207. Course Schedule](coding/graphs/0207-course-schedule/README.md) (Medium)
- [743. Network Delay Time](coding/graphs/0743-network-delay-time/README.md) (Medium) ○
- [778. Swim in Rising Water](coding/graphs/0778-swim-in-rising-water/README.md) (Hard)
- [1970. Last Day Where You Can Still Cross](coding/graphs/1970-last-day-to-cross/README.md) (Hard)

</details>

<details><summary>Greedy and DP (4)</summary>

- [53. Maximum Subarray](coding/greedy-and-dp/0053-maximum-subarray/README.md) (Medium) ○
- [118. Pascal's Triangle](coding/greedy-and-dp/0118-pascals-triangle/README.md) (Easy) ○
- [121. Best Time to Buy and Sell Stock](coding/greedy-and-dp/0121-buy-and-sell-stock/README.md) (Easy) ○
- [122. Best Time to Buy and Sell Stock II](coding/greedy-and-dp/0122-buy-and-sell-stock-ii/README.md) (Medium)

</details>

<details><summary>Linked list (1)</summary>

- [2. Add Two Numbers](coding/linked-list/0002-add-two-numbers/README.md) (Medium)

</details>

<details><summary>Math (4)</summary>

- [7. Reverse Integer](coding/math/0007-reverse-integer/README.md) (Medium)
- [9. Palindrome Number](coding/math/0009-palindrome-number/README.md) (Easy)
- [2235. Add Two Integers](coding/math/2235-add-two-integers/README.md) (Easy) ○
- [3871. Count Commas in Range II](coding/math/3871-count-commas-ii/README.md) (Medium) ○

</details>

<details><summary>Prefix sums (2)</summary>

- [525. Contiguous Array](coding/prefix-sums/0525-contiguous-array/README.md) (Medium) ○
- [560. Subarray Sum Equals K](coding/prefix-sums/0560-subarray-sum-equals-k/README.md) (Medium) ○

</details>

<details><summary>Sliding window (5)</summary>

- [3. Longest Substring Without Repeating Characters](coding/sliding-window/0003-longest-substring-without-repeating/README.md) (Medium)
- [424. Longest Repeating Character Replacement](coding/sliding-window/0424-character-replacement/README.md) (Medium) ○
- [713. Subarray Product Less Than K](coding/sliding-window/0713-product-less-than-k/README.md) (Medium) ○
- [904. Fruit Into Baskets](coding/sliding-window/0904-fruit-into-baskets/README.md) (Medium) ○
- [1658. Minimum Operations to Reduce X to Zero](coding/sliding-window/1658-reduce-x-to-zero/README.md) (Medium) ○

</details>

<details><summary>SQL (1)</summary>

- [175. Combine Two Tables](coding/sql/0175-combine-two-tables/README.md) (Easy) ○

</details>

<details><summary>Stack (2)</summary>

- [20. Valid Parentheses](coding/stack/0020-valid-parentheses/README.md) (Easy) ○
- [678. Valid Parenthesis String](coding/stack/0678-valid-parenthesis-string/README.md) (Medium) ○

</details>

<details><summary>Strings (1)</summary>

- [28. Find the Index of the First Occurrence in a String](coding/strings/0028-first-occurrence/README.md) (Easy) ○

</details>

<details><summary>Trees (4)</summary>

- [98. Validate Binary Search Tree](coding/trees/0098-validate-binary-search-tree/README.md) (Medium)
- [102. Binary Tree Level Order Traversal](coding/trees/0102-level-order-traversal/README.md) (Medium) ○
- [104. Maximum Depth of Binary Tree](coding/trees/0104-maximum-depth-of-binary-tree/README.md) (Easy)
- [110. Balanced Binary Tree](coding/trees/0110-balanced-binary-tree/README.md) (Easy)

</details>

<details><summary>Two pointers (5)</summary>

- [5. Longest Palindromic Substring](coding/two-pointers/0005-longest-palindromic-substring/README.md) (Medium)
- [11. Container With Most Water](coding/two-pointers/0011-container-with-most-water/README.md) (Medium)
- [15. 3Sum](coding/two-pointers/0015-3sum/README.md) (Medium) ○
- [26. Remove Duplicates from Sorted Array](coding/two-pointers/0026-remove-duplicates-sorted/README.md) (Easy) ○
- [88. Merge Sorted Array](coding/two-pointers/0088-merge-sorted-array/README.md) (Easy) ○

</details>

### Data coding

<details><summary>Cleaning and transforms (7)</summary>

- [How do you scale a feature without looking at the test data?](data-coding/cleaning-and-transforms.md#how-do-you-scale-a-feature-without-looking-at-the-test-data)
- [How do you rescale values to a fixed range?](data-coding/cleaning-and-transforms.md#how-do-you-rescale-values-to-a-fixed-range)
- [How do you turn categories into 0/1 columns?](data-coding/cleaning-and-transforms.md#how-do-you-turn-categories-into-01-columns)
- [How do you flag unusual values in a small sample?](data-coding/cleaning-and-transforms.md#how-do-you-flag-unusual-values-in-a-small-sample)
- [What do you do with a column that has gaps?](data-coding/cleaning-and-transforms.md#what-do-you-do-with-a-column-that-has-gaps)
- [How do you smooth daily numbers in linear time?](data-coding/cleaning-and-transforms.md#how-do-you-smooth-daily-numbers-in-linear-time)
- [What is wrong with this lag feature?](data-coding/cleaning-and-transforms.md#what-is-wrong-with-this-lag-feature)

</details>

<details><summary>Correlation and regression (4)</summary>

- [How do you compare the directions of two vectors?](data-coding/correlation-and-regression.md#how-do-you-compare-the-directions-of-two-vectors)
- [How closely do two lists follow a straight line?](data-coding/correlation-and-regression.md#how-closely-do-two-lists-follow-a-straight-line)
- [How do you measure a trend that is not a straight line?](data-coding/correlation-and-regression.md#how-do-you-measure-a-trend-that-is-not-a-straight-line)
- [How do you find the least-squares line through some points?](data-coding/correlation-and-regression.md#how-do-you-find-the-least-squares-line-through-some-points)

</details>

<details><summary>Descriptive statistics (6)</summary>

- [How do you find the middle value of a list without a full sort?](data-coding/descriptive-stats.md#how-do-you-find-the-middle-value-of-a-list-without-a-full-sort)
- [Which value sits a given share of the way through the data?](data-coding/descriptive-stats.md#which-value-sits-a-given-share-of-the-way-through-the-data)
- [How do you average numbers that you can read only once?](data-coding/descriptive-stats.md#how-do-you-average-numbers-that-you-can-read-only-once)
- [How do you measure the spread of a sample in code?](data-coding/descriptive-stats.md#how-do-you-measure-the-spread-of-a-sample-in-code)
- [Which value occurs most often, and what if several do?](data-coding/descriptive-stats.md#which-value-occurs-most-often-and-what-if-several-do)
- [How do you sort numbers into histogram bins?](data-coding/descriptive-stats.md#how-do-you-sort-numbers-into-histogram-bins)

</details>

<details><summary>Entropy and loss (3)</summary>

- [How do you compute softmax and log loss without overflow?](data-coding/entropy-and-loss.md#how-do-you-compute-softmax-and-log-loss-without-overflow)
- [How do you choose a split by information gain?](data-coding/entropy-and-loss.md#how-do-you-choose-a-split-by-information-gain)
- [What is wrong with this softmax function?](data-coding/entropy-and-loss.md#what-is-wrong-with-this-softmax-function)

</details>

<details><summary>General patterns (4)</summary>

- [Where does a value first occur in a sorted list?](data-coding/general-patterns.md#where-does-a-value-first-occur-in-a-sorted-list)
- [How do you point to the first wrong bracket in a text?](data-coding/general-patterns.md#how-do-you-point-to-the-first-wrong-bracket-in-a-text)
- [How do you rank words by how often they occur?](data-coding/general-patterns.md#how-do-you-rank-words-by-how-often-they-occur)
- [How do you multiply tables of numbers, row by row?](data-coding/general-patterns.md#how-do-you-multiply-tables-of-numbers-row-by-row)

</details>

<details><summary>Model evaluation (8)</summary>

- [How do you hold out rows and keep each label with its features?](data-coding/model-evaluation.md#how-do-you-hold-out-rows-and-keep-each-label-with-its-features)
- [How do you keep the class shares equal in both parts of a split?](data-coding/model-evaluation.md#how-do-you-keep-the-class-shares-equal-in-both-parts-of-a-split)
- [How do you rotate the held-out rows so that each is tested once?](data-coding/model-evaluation.md#how-do-you-rotate-the-held-out-rows-so-that-each-is-tested-once)
- [How do you score a yes/no classifier?](data-coding/model-evaluation.md#how-do-you-score-a-yesno-classifier)
- [Which classes does a classifier mix up?](data-coding/model-evaluation.md#which-classes-does-a-classifier-mix-up)
- [Why does this accuracy per class look too good?](data-coding/model-evaluation.md#why-does-this-accuracy-per-class-look-too-good)
- [How do you check whether predicted probabilities can be trusted?](data-coding/model-evaluation.md#how-do-you-check-whether-predicted-probabilities-can-be-trusted)
- [How far off are the predictions of a regression model?](data-coding/model-evaluation.md#how-far-off-are-the-predictions-of-a-regression-model)

</details>

<details><summary>Probability and simulation (10)</summary>

- [How do you check whether counts fit a Poisson model?](data-coding/probability-and-simulation.md#how-do-you-check-whether-counts-fit-a-poisson-model)
- [How likely are exactly k successes in n tries?](data-coding/probability-and-simulation.md#how-likely-are-exactly-k-successes-in-n-tries)
- [How do you turn uniform random numbers into other distributions?](data-coding/probability-and-simulation.md#how-do-you-turn-uniform-random-numbers-into-other-distributions)
- [How do you pick items in proportion to their weights?](data-coding/probability-and-simulation.md#how-do-you-pick-items-in-proportion-to-their-weights)
- [How do you shuffle a list so that every order is equally likely?](data-coding/probability-and-simulation.md#how-do-you-shuffle-a-list-so-that-every-order-is-equally-likely)
- [How do you measure an area with random points?](data-coding/probability-and-simulation.md#how-do-you-measure-an-area-with-random-points)
- [How do you compute an integral with random numbers?](data-coding/probability-and-simulation.md#how-do-you-compute-an-integral-with-random-numbers)
- [How likely is an event that is hard to calculate?](data-coding/probability-and-simulation.md#how-likely-is-an-event-that-is-hard-to-calculate)
- [How do you know how far to trust a simulated number?](data-coding/probability-and-simulation.md#how-do-you-know-how-far-to-trust-a-simulated-number)
- [How long does it take on average until a pattern appears?](data-coding/probability-and-simulation.md#how-long-does-it-take-on-average-until-a-pattern-appears)

</details>

<details><summary>Ranking metrics (3)</summary>

- [How do you score the first k search results?](data-coding/ranking-metrics.md#how-do-you-score-the-first-k-search-results)
- [How do you score a ranking with graded relevance?](data-coding/ranking-metrics.md#how-do-you-score-a-ranking-with-graded-relevance)
- [How well do scores rank the positives above the negatives?](data-coding/ranking-metrics.md#how-well-do-scores-rank-the-positives-above-the-negatives)

</details>

<details><summary>Resampling and test planning (3)</summary>

- [How do you test whether two groups differ by more than chance?](data-coding/resampling.md#how-do-you-test-whether-two-groups-differ-by-more-than-chance)
- [How precise is a median from nine values?](data-coding/resampling.md#how-precise-is-a-median-from-nine-values)
- [How do you find the sample size for an A/B test by simulation?](data-coding/resampling.md#how-do-you-find-the-sample-size-for-an-ab-test-by-simulation)

</details>

<details><summary>Streams (4)</summary>

- [How do you keep the middle value up to date while numbers arrive?](data-coding/streaming.md#how-do-you-keep-the-middle-value-up-to-date-while-numbers-arrive)
- [How do you track mean and variance while values stream in?](data-coding/streaming.md#how-do-you-track-mean-and-variance-while-values-stream-in)
- [How do you smooth a series so that recent values count more?](data-coding/streaming.md#how-do-you-smooth-a-series-so-that-recent-values-count-more)
- [How do you pick k random items from a stream of unknown length?](data-coding/streaming.md#how-do-you-pick-k-random-items-from-a-stream-of-unknown-length)

</details>

<details><summary>Tables and events (5)</summary>

- [How do you join two tables by a key?](data-coding/tables-and-events.md#how-do-you-join-two-tables-by-a-key)
- [How do you keep only the newest row per key?](data-coding/tables-and-events.md#how-do-you-keep-only-the-newest-row-per-key)
- [How do you group events into sessions?](data-coding/tables-and-events.md#how-do-you-group-events-into-sessions)
- [How do you compute one number per group from a list of rows?](data-coding/tables-and-events.md#how-do-you-compute-one-number-per-group-from-a-list-of-rows)
- [How do you turn raw predictions into a finding?](data-coding/tables-and-events.md#how-do-you-turn-raw-predictions-into-a-finding)

</details>

### Machine learning

<details><summary>Coding tasks (8)</summary>

- [Reverse a linked list in place](machine-learning/coding-tasks.md#reverse-a-linked-list-in-place)
- [Reverse the bits of a number](machine-learning/coding-tasks.md#reverse-the-bits-of-a-number)
- [Compute a square root with basic arithmetic](machine-learning/coding-tasks.md#compute-a-square-root-with-basic-arithmetic)
- [Build an integral image and query region sums](machine-learning/coding-tasks.md#build-an-integral-image-and-query-region-sums)
- [Label connected components in a binary image](machine-learning/coding-tasks.md#label-connected-components-in-a-binary-image)
- [Implement non-maximum suppression](machine-learning/coding-tasks.md#implement-non-maximum-suppression)
- [Compute the receptive field of a CNN](machine-learning/coding-tasks.md#compute-the-receptive-field-of-a-cnn)
- [Write a sparse matrix class](machine-learning/coding-tasks.md#write-a-sparse-matrix-class)

</details>

<details><summary>Computer vision (11)</summary>

- [How does a convolution layer work, and what sets its output shape?](machine-learning/computer-vision.md#how-does-a-convolution-layer-work-and-what-sets-its-output-shape)
- [Why use convolutions for images instead of fully connected layers?](machine-learning/computer-vision.md#why-use-convolutions-for-images-instead-of-fully-connected-layers)
- [Are CNNs translation invariant?](machine-learning/computer-vision.md#are-cnns-translation-invariant)
- [Why do classification CNNs use max pooling?](machine-learning/computer-vision.md#why-do-classification-cnns-use-max-pooling)
- [Why use many 3x3 kernels instead of a few large ones?](machine-learning/computer-vision.md#why-use-many-3x3-kernels-instead-of-a-few-large-ones)
- [Why do segmentation networks use an encoder and a decoder?](machine-learning/computer-vision.md#why-do-segmentation-networks-use-an-encoder-and-a-decoder)
- [How do R-CNN detectors work?](machine-learning/computer-vision.md#how-do-r-cnn-detectors-work)
- [How do you fit a plane to noisy points that contain outliers?](machine-learning/computer-vision.md#how-do-you-fit-a-plane-to-noisy-points-that-contain-outliers)
- [How does content-based image retrieval work?](machine-learning/computer-vision.md#how-does-content-based-image-retrieval-work)
- [What is image registration, and how do sparse and dense optical flow differ?](machine-learning/computer-vision.md#what-is-image-registration-and-how-do-sparse-and-dense-optical-flow-differ)
- [How would you build a 3D model of an object from color and depth images?](machine-learning/computer-vision.md#how-would-you-build-a-3d-model-of-an-object-from-color-and-depth-images)

</details>

<details><summary>Data and features (4)</summary>

- [Which models need scaled features?](machine-learning/data-and-features.md#which-models-need-scaled-features)
- [When do you use label encoding, and when one-hot encoding?](machine-learning/data-and-features.md#when-do-you-use-label-encoding-and-when-one-hot-encoding)
- [What is data augmentation?](machine-learning/data-and-features.md#what-is-data-augmentation)
- [What features can you build from text?](machine-learning/data-and-features.md#what-features-can-you-build-from-text)

</details>

<details><summary>Model evaluation (8)</summary>

- [What are the training, validation and test sets for?](machine-learning/evaluation.md#what-are-the-training-validation-and-test-sets-for)
- [How many folds should cross-validation use?](machine-learning/evaluation.md#how-many-folds-should-cross-validation-use)
- [What is stratified cross-validation, and when should you use it?](machine-learning/evaluation.md#what-is-stratified-cross-validation-and-when-should-you-use-it)
- [What is wrong with a new random split for each model?](machine-learning/evaluation.md#what-is-wrong-with-a-new-random-split-for-each-model)
- [What are precision, recall and F1, and when is accuracy misleading?](machine-learning/evaluation.md#what-are-precision-recall-and-f1-and-when-is-accuracy-misleading)
- [What is a ROC curve, and when would you use PR-AUC instead?](machine-learning/evaluation.md#what-is-a-roc-curve-and-when-would-you-use-pr-auc-instead)
- [What can you do when one class is rare?](machine-learning/evaluation.md#what-can-you-do-when-one-class-is-rare)
- [How does data leakage happen, and how do you prevent it?](machine-learning/evaluation.md#how-does-data-leakage-happen-and-how-do-you-prevent-it)

</details>

<details><summary>Machine learning fundamentals (8)</summary>

- [How do supervised, unsupervised and reinforcement learning differ?](machine-learning/fundamentals.md#how-do-supervised-unsupervised-and-reinforcement-learning-differ)
- [What is the difference between instance-based and model-based learning?](machine-learning/fundamentals.md#what-is-the-difference-between-instance-based-and-model-based-learning)
- [What is the difference between a generative and a discriminative model?](machine-learning/fundamentals.md#what-is-the-difference-between-a-generative-and-a-discriminative-model)
- [What is the Turing test?](machine-learning/fundamentals.md#what-is-the-turing-test)
- [How can you tell that a model overfits?](machine-learning/fundamentals.md#how-can-you-tell-that-a-model-overfits)
- [How do you reduce overfitting?](machine-learning/fundamentals.md#how-do-you-reduce-overfitting)
- [What are underfitting and the bias-variance tradeoff?](machine-learning/fundamentals.md#what-are-underfitting-and-the-bias-variance-tradeoff)
- [What is regularization, and how do L1 and L2 differ?](machine-learning/fundamentals.md#what-is-regularization-and-how-do-l1-and-l2-differ)

</details>

<details><summary>Linear models, loss functions and optimization (7)</summary>

- [How does logistic regression classify?](machine-learning/linear-models-and-optimization.md#how-does-logistic-regression-classify)
- [What is a loss function, and which one do you choose?](machine-learning/linear-models-and-optimization.md#what-is-a-loss-function-and-which-one-do-you-choose)
- [How does gradient descent work?](machine-learning/linear-models-and-optimization.md#how-does-gradient-descent-work)
- [How do you choose and schedule the learning rate?](machine-learning/linear-models-and-optimization.md#how-do-you-choose-and-schedule-the-learning-rate)
- [How do batch, stochastic and mini-batch gradient descent differ?](machine-learning/linear-models-and-optimization.md#how-do-batch-stochastic-and-mini-batch-gradient-descent-differ)
- [What are an epoch, a batch and an iteration?](machine-learning/linear-models-and-optimization.md#what-are-an-epoch-a-batch-and-an-iteration)
- [What is momentum in neural network training?](machine-learning/linear-models-and-optimization.md#what-is-momentum-in-neural-network-training)

</details>

<details><summary>Neural networks (7)</summary>

- [Which activation functions do you know?](machine-learning/neural-networks.md#which-activation-functions-do-you-know)
- [Why is ReLU preferred over sigmoid in hidden layers?](machine-learning/neural-networks.md#why-is-relu-preferred-over-sigmoid-in-hidden-layers)
- [What is the vanishing gradient problem?](machine-learning/neural-networks.md#what-is-the-vanishing-gradient-problem)
- [What is batch normalization, and why does it help?](machine-learning/neural-networks.md#what-is-batch-normalization-and-why-does-it-help)
- [What is dropout?](machine-learning/neural-networks.md#what-is-dropout)
- [Why were residual networks important?](machine-learning/neural-networks.md#why-were-residual-networks-important)
- [What are the parts of a GAN, and how is it trained?](machine-learning/neural-networks.md#what-are-the-parts-of-a-gan-and-how-is-it-trained)

</details>

<details><summary>Sequence models (3)</summary>

- [What kinds of recurrent neural networks are there?](machine-learning/sequence-models.md#what-kinds-of-recurrent-neural-networks-are-there)
- [What is an LSTM, and what are its parts?](machine-learning/sequence-models.md#what-is-an-lstm-and-what-are-its-parts)
- [How do LSTMs and transformers differ?](machine-learning/sequence-models.md#how-do-lstms-and-transformers-differ)

</details>

<details><summary>Trees and ensembles (2)</summary>

- [Why do ensembles often beat a single model?](machine-learning/trees-and-ensembles.md#why-do-ensembles-often-beat-a-single-model)
- [How do bagging and boosting differ?](machine-learning/trees-and-ensembles.md#how-do-bagging-and-boosting-differ)

</details>

<details><summary>Unsupervised learning and dimensionality reduction (8)</summary>

- [What is the curse of dimensionality, and how do you deal with it?](machine-learning/unsupervised-and-dimensionality.md#what-is-the-curse-of-dimensionality-and-how-do-you-deal-with-it)
- [How does principal component analysis (PCA) work?](machine-learning/unsupervised-and-dimensionality.md#how-does-principal-component-analysis-pca-work)
- [How do LDA and PCA differ for dimensionality reduction?](machine-learning/unsupervised-and-dimensionality.md#how-do-lda-and-pca-differ-for-dimensionality-reduction)
- [What is t-SNE?](machine-learning/unsupervised-and-dimensionality.md#what-is-t-sne)
- [When do you use t-SNE, and when PCA?](machine-learning/unsupervised-and-dimensionality.md#when-do-you-use-t-sne-and-when-pca)
- [What is UMAP?](machine-learning/unsupervised-and-dimensionality.md#what-is-umap)
- [How do t-SNE and UMAP differ?](machine-learning/unsupervised-and-dimensionality.md#how-do-t-sne-and-umap-differ)
- [What is an autoencoder, and what is it used for?](machine-learning/unsupervised-and-dimensionality.md#what-is-an-autoencoder-and-what-is-it-used-for)

</details>

### Statistics

<details><summary>Bayesian and causal reasoning (5)</summary>

- [Why is correlation not causation?](statistics/bayesian-and-causal.md#why-is-correlation-not-causation)
- [How much does a prior change the answer?](statistics/bayesian-and-causal.md#how-much-does-a-prior-change-the-answer)
- [Which variables should you not control for?](statistics/bayesian-and-causal.md#which-variables-should-you-not-control-for)
- [When can you trust a difference in differences?](statistics/bayesian-and-causal.md#when-can-you-trust-a-difference-in-differences)
- [A reward starts at 100 points. How do you measure its effect?](statistics/bayesian-and-causal.md#a-reward-starts-at-100-points-how-do-you-measure-its-effect)

</details>

<details><summary>Descriptive statistics (8)</summary>

- [When is the median better than the mean?](statistics/descriptive.md#when-is-the-median-better-than-the-mean)
- [What is the mode, and when is it useful?](statistics/descriptive.md#what-is-the-mode-and-when-is-it-useful)
- [What is covariance, and how is it related to correlation?](statistics/descriptive.md#what-is-covariance-and-how-is-it-related-to-correlation)
- [When do you report a standard deviation, and when a standard error?](statistics/descriptive.md#when-do-you-report-a-standard-deviation-and-when-a-standard-error)
- [How can a few users dominate an average?](statistics/descriptive.md#how-can-a-few-users-dominate-an-average)
- [When does a log scale help?](statistics/descriptive.md#when-does-a-log-scale-help)
- [How can a rate rise in every group but fall overall?](statistics/descriptive.md#how-can-a-rate-rise-in-every-group-but-fall-overall)
- [How does selection bias change an answer?](statistics/descriptive.md#how-does-selection-bias-change-an-answer)

</details>

<details><summary>Experiments (6)</summary>

- [How many users does an A/B test need?](statistics/experiments.md#how-many-users-does-an-ab-test-need)
- [Why not stop a test as soon as it is significant?](statistics/experiments.md#why-not-stop-a-test-as-soon-as-it-is-significant)
- [An A/B test has 50,600 users in one group and 49,400 in the other. Is that a problem?](statistics/experiments.md#an-ab-test-has-50600-users-in-one-group-and-49400-in-the-other-is-that-a-problem)
- [One user makes many requests. How do you compute the error?](statistics/experiments.md#one-user-makes-many-requests-how-do-you-compute-the-error)
- [How do you make a test more sensitive without more users?](statistics/experiments.md#how-do-you-make-a-test-more-sensitive-without-more-users)
- [What if treated users affect the control group?](statistics/experiments.md#what-if-treated-users-affect-the-control-group)

</details>

<details><summary>Inference and hypothesis tests (9)</summary>

- [What is the bootstrap, and when do you use it?](statistics/inference-and-tests.md#what-is-the-bootstrap-and-when-do-you-use-it)
- [How does a t-test work, and which version do you pick?](statistics/inference-and-tests.md#how-does-a-t-test-work-and-which-version-do-you-pick)
- [How large must a sample be before you can use a normal interval?](statistics/inference-and-tests.md#how-large-must-a-sample-be-before-you-can-use-a-normal-interval)
- [Two confidence intervals overlap. Are the values the same?](statistics/inference-and-tests.md#two-confidence-intervals-overlap-are-the-values-the-same)
- [The p-value is 0.03. What may you conclude?](statistics/inference-and-tests.md#the-p-value-is-003-what-may-you-conclude)
- [You test 20 metrics and one is significant. What now?](statistics/inference-and-tests.md#you-test-20-metrics-and-one-is-significant-what-now)
- [When is a significant result not important?](statistics/inference-and-tests.md#when-is-a-significant-result-not-important)
- [How does maximum likelihood estimate a parameter?](statistics/inference-and-tests.md#how-does-maximum-likelihood-estimate-a-parameter)
- [The test is unclear, and the team wants a yes or no. What do you say?](statistics/inference-and-tests.md#the-test-is-unclear-and-the-team-wants-a-yes-or-no-what-do-you-say)

</details>

<details><summary>Probability and distributions (11)</summary>

- [How do you compute the probability of combined events?](statistics/probability-and-distributions.md#how-do-you-compute-the-probability-of-combined-events)
- [How do you use Bayes' theorem?](statistics/probability-and-distributions.md#how-do-you-use-bayes-theorem)
- [How do you compute an expected value?](statistics/probability-and-distributions.md#how-do-you-compute-an-expected-value)
- [Which distributions come up most, and what does each one model?](statistics/probability-and-distributions.md#which-distributions-come-up-most-and-what-does-each-one-model)
- [How does a computer make random numbers?](statistics/probability-and-distributions.md#how-does-a-computer-make-random-numbers)
- [Can two variables be uncorrelated but dependent?](statistics/probability-and-distributions.md#can-two-variables-be-uncorrelated-but-dependent)
- [What is the variance of a sum or an average?](statistics/probability-and-distributions.md#what-is-the-variance-of-a-sum-or-an-average)
- [No failures in 300 runs: how high can the failure rate be?](statistics/probability-and-distributions.md#no-failures-in-300-runs-how-high-can-the-failure-rate-be)
- [What if counts vary more than a Poisson model allows?](statistics/probability-and-distributions.md#what-if-counts-vary-more-than-a-poisson-model-allows)
- [Why is the average wait for a bus longer than half the average gap?](statistics/probability-and-distributions.md#why-is-the-average-wait-for-a-bus-longer-than-half-the-average-gap)
- [What can you say about a tail without knowing the distribution?](statistics/probability-and-distributions.md#what-can-you-say-about-a-tail-without-knowing-the-distribution)

</details>

<details><summary>Regression (7)</summary>

- [What is a loss function?](statistics/regression.md#what-is-a-loss-function)
- [Why does linear regression minimize squared errors?](statistics/regression.md#why-does-linear-regression-minimize-squared-errors)
- [Two features carry the same signal. What happens to their coefficients?](statistics/regression.md#two-features-carry-the-same-signal-what-happens-to-their-coefficients)
- [One point changes the slope. What do you do?](statistics/regression.md#one-point-changes-the-slope-what-do-you-do)
- [How do you read a model with an interaction?](statistics/regression.md#how-do-you-read-a-model-with-an-interaction)
- [What does R squared not tell you?](statistics/regression.md#what-does-r-squared-not-tell-you)
- [Why do the worst cases improve without any treatment?](statistics/regression.md#why-do-the-worst-cases-improve-without-any-treatment)

</details>

<details><summary>Time series and missing data (3)</summary>

- [Why is an interval from daily data often too narrow?](statistics/time-series-and-missing-data.md#why-is-an-interval-from-daily-data-often-too-narrow)
- [Which baseline must a forecast beat?](statistics/time-series-and-missing-data.md#which-baseline-must-a-forecast-beat)
- [What goes wrong when you fill gaps with the mean?](statistics/time-series-and-missing-data.md#what-goes-wrong-when-you-fill-gaps-with-the-mean)

</details>

### NLP

<details><summary>Language models, summarization and evaluation (5)</summary>

- [What is an n-gram language model?](nlp/language-models-and-evaluation.md#what-is-an-n-gram-language-model)
- [What does the Markov assumption mean for a bigram model?](nlp/language-models-and-evaluation.md#what-does-the-markov-assumption-mean-for-a-bigram-model)
- [What is perplexity?](nlp/language-models-and-evaluation.md#what-is-perplexity)
- [Which approaches to text summarization are there?](nlp/language-models-and-evaluation.md#which-approaches-to-text-summarization-are-there)
- [Which metrics fit which NLP task?](nlp/language-models-and-evaluation.md#which-metrics-fit-which-nlp-task)

</details>

<details><summary>Text processing and structure (6)</summary>

- [What are the usual text preprocessing steps?](nlp/text-processing.md#what-are-the-usual-text-preprocessing-steps)
- [What do you do first with a new text dataset?](nlp/text-processing.md#what-do-you-do-first-with-a-new-text-dataset)
- [How do stemming and lemmatization differ?](nlp/text-processing.md#how-do-stemming-and-lemmatization-differ)
- [How would you do part-of-speech tagging?](nlp/text-processing.md#how-would-you-do-part-of-speech-tagging)
- [What is dependency parsing?](nlp/text-processing.md#what-is-dependency-parsing)
- [What kinds of ambiguity appear in language?](nlp/text-processing.md#what-kinds-of-ambiguity-appear-in-language)

</details>

<details><summary>Text representation (5)</summary>

- [What is the bag-of-words model?](nlp/text-representation.md#what-is-the-bag-of-words-model)
- [What does TF-IDF measure?](nlp/text-representation.md#what-does-tf-idf-measure)
- [What is latent semantic indexing?](nlp/text-representation.md#what-is-latent-semantic-indexing)
- [What is a word embedding?](nlp/text-representation.md#what-is-a-word-embedding)
- [Which word embedding methods are common?](nlp/text-representation.md#which-word-embedding-methods-are-common)

</details>

### LLM

<details><summary>Applications (11)</summary>

- [Where are LLMs used today?](llm/applications.md#where-are-llms-used-today)
- [How are LLMs adapted to specific domains?](llm/applications.md#how-are-llms-adapted-to-specific-domains)
- [How do LLMs help with sentiment analysis?](llm/applications.md#how-do-llms-help-with-sentiment-analysis)
- [How do LLMs generate text, and how do you control the output?](llm/applications.md#how-do-llms-generate-text-and-how-do-you-control-the-output)
- [How can LLMs be used for translation?](llm/applications.md#how-can-llms-be-used-for-translation)
- [How are LLMs used in chatbots and conversational AI?](llm/applications.md#how-are-llms-used-in-chatbots-and-conversational-ai)
- [How do LLMs improve search and document summarization?](llm/applications.md#how-do-llms-improve-search-and-document-summarization)
- [How would you build a chatbot on top of an LLM?](llm/applications.md#how-would-you-build-a-chatbot-on-top-of-an-llm)
- [How would you design a system that turns text into code?](llm/applications.md#how-would-you-design-a-system-that-turns-text-into-code) ○
- [How could LLMs power personalized content recommendations?](llm/applications.md#how-could-llms-power-personalized-content-recommendations) ○
- [Which future uses of LLMs are being researched?](llm/applications.md#which-future-uses-of-llms-are-being-researched) ○

</details>

<details><summary>Coding exercises (10)</summary>

- [Write a Python function that tokenizes text for GPT-2.](llm/coding-exercises.md#write-a-python-function-that-tokenizes-text-for-gpt-2) ○
- [Implement a simple transformer block in PyTorch or TensorFlow.](llm/coding-exercises.md#implement-a-simple-transformer-block-in-pytorch-or-tensorflow) ○
- [Train a very small transformer on a short text corpus.](llm/coding-exercises.md#train-a-very-small-transformer-on-a-short-text-corpus) ○
- [Write a greedy decoding function for a pretrained transformer.](llm/coding-exercises.md#write-a-greedy-decoding-function-for-a-pretrained-transformer) ○
- [Implement beam search for a language model.](llm/coding-exercises.md#implement-beam-search-for-a-language-model) ○
- [Plot the attention weights of a pretrained transformer.](llm/coding-exercises.md#plot-the-attention-weights-of-a-pretrained-transformer) ○
- [Adapt a pretrained BERT model to a classification task.](llm/coding-exercises.md#adapt-a-pretrained-bert-model-to-a-classification-task) ○
- [Write a transformer loss for forward and backward prediction.](llm/coding-exercises.md#write-a-transformer-loss-for-forward-and-backward-prediction) ○
- [Fine-tune GPT-2 to write in the style of one author.](llm/coding-exercises.md#fine-tune-gpt-2-to-write-in-the-style-of-one-author) ○
- [Summarize text with a pretrained T5 model.](llm/coding-exercises.md#summarize-text-with-a-pretrained-t5-model) ○

</details>

<details><summary>Evaluation and deployment (6)</summary>

- [How do you evaluate a fine-tuned LLM?](llm/evaluation-and-deployment.md#how-do-you-evaluate-a-fine-tuned-llm)
- [How do you deploy an LLM efficiently in production?](llm/evaluation-and-deployment.md#how-do-you-deploy-an-llm-efficiently-in-production) ○
- [How do you monitor and maintain an LLM in production?](llm/evaluation-and-deployment.md#how-do-you-monitor-and-maintain-an-llm-in-production) ○
- [How would you A/B test a new version of an LLM application?](llm/evaluation-and-deployment.md#how-would-you-ab-test-a-new-version-of-an-llm-application) ○
- [How do you version models when an LLM in production is updated?](llm/evaluation-and-deployment.md#how-do-you-version-models-when-an-llm-in-production-is-updated)
- [How do you roll back to an earlier model quickly when something fails?](llm/evaluation-and-deployment.md#how-do-you-roll-back-to-an-earlier-model-quickly-when-something-fails)

</details>

<details><summary>Model families (6)</summary>

- [What is BERT, and why did it matter?](llm/model-families.md#what-is-bert-and-why-did-it-matter)
- [What changed between GPT-3 and GPT-4?](llm/model-families.md#what-changed-between-gpt-3-and-gpt-4)
- [How do the GPT models work?](llm/model-families.md#how-do-the-gpt-models-work) ○
- [What is the main idea of T5?](llm/model-families.md#what-is-the-main-idea-of-t5) ○
- [What does RoBERTa change compared with BERT?](llm/model-families.md#what-does-roberta-change-compared-with-bert) ○
- [How is masking used in models such as BERT?](llm/model-families.md#how-is-masking-used-in-models-such-as-bert) ○

</details>

<details><summary>Tokenization and data (5)</summary>

- [Why do LLMs use subword tokens, and how does byte pair encoding work?](llm/tokenization-and-data.md#why-do-llms-use-subword-tokens-and-how-does-byte-pair-encoding-work)
- [Which steps does a tokenizer run, and why?](llm/tokenization-and-data.md#which-steps-does-a-tokenizer-run-and-why) ○
- [Which preprocessing steps matter most for LLM input data?](llm/tokenization-and-data.md#which-preprocessing-steps-matter-most-for-llm-input-data) ○
- [How is a vocabulary built and maintained for an LLM?](llm/tokenization-and-data.md#how-is-a-vocabulary-built-and-maintained-for-an-llm) ○
- [What needs attention when an LLM must support several languages?](llm/tokenization-and-data.md#what-needs-attention-when-an-llm-must-support-several-languages) ○

</details>

<details><summary>Training and adaptation (15)</summary>

- [What is the difference between pretraining and fine-tuning?](llm/training-and-adaptation.md#what-is-the-difference-between-pretraining-and-fine-tuning)
- [How do you choose between prompting, RAG and fine-tuning?](llm/training-and-adaptation.md#how-do-you-choose-between-prompting-rag-and-fine-tuning)
- [How do zero-shot and few-shot prompting differ, and what can LLMs do with each?](llm/training-and-adaptation.md#how-do-zero-shot-and-few-shot-prompting-differ-and-what-can-llms-do-with-each) ○
- [How do hyperparameters change the performance of an LLM?](llm/training-and-adaptation.md#how-do-hyperparameters-change-the-performance-of-an-llm) ○
- [Why use a learning rate schedule when training an LLM?](llm/training-and-adaptation.md#why-use-a-learning-rate-schedule-when-training-an-llm) ○
- [How do batch size and sequence length affect LLM training?](llm/training-and-adaptation.md#how-do-batch-size-and-sequence-length-affect-llm-training) ○
- [What is gradient checkpointing, and what does it trade?](llm/training-and-adaptation.md#what-is-gradient-checkpointing-and-what-does-it-trade) ○
- [How can you cut the memory an LLM needs during training?](llm/training-and-adaptation.md#how-can-you-cut-the-memory-an-llm-needs-during-training) ○
- [How is knowledge distillation applied to LLMs?](llm/training-and-adaptation.md#how-is-knowledge-distillation-applied-to-llms) ○
- [How do you prevent overfitting in an LLM?](llm/training-and-adaptation.md#how-do-you-prevent-overfitting-in-an-llm) ○
- [How do you choose hardware for training an LLM?](llm/training-and-adaptation.md#how-do-you-choose-hardware-for-training-an-llm) ○
- [How is LLM training spread over several GPUs?](llm/training-and-adaptation.md#how-is-llm-training-spread-over-several-gpus) ○
- [How is reinforcement learning used to train or tune LLMs?](llm/training-and-adaptation.md#how-is-reinforcement-learning-used-to-train-or-tune-llms) ○
- [What is catastrophic forgetting in LLMs, and how can it be reduced?](llm/training-and-adaptation.md#what-is-catastrophic-forgetting-in-llms-and-how-can-it-be-reduced) ○
- [What role can GANs play in text generation?](llm/training-and-adaptation.md#what-role-can-gans-play-in-text-generation) ○

</details>

<details><summary>Transformer basics (11)</summary>

- [What is a large language model, and how does it work?](llm/transformer-basics.md#what-is-a-large-language-model-and-how-does-it-work)
- [What is a transformer?](llm/transformer-basics.md#what-is-a-transformer)
- [What do the encoder and the decoder do?](llm/transformer-basics.md#what-do-the-encoder-and-the-decoder-do)
- [How does attention work in a transformer?](llm/transformer-basics.md#how-does-attention-work-in-a-transformer)
- [What are positional encodings, and why are they needed?](llm/transformer-basics.md#what-are-positional-encodings-and-why-are-they-needed)
- [How do LLMs connect information that is far apart in a text?](llm/transformer-basics.md#how-do-llms-connect-information-that-is-far-apart-in-a-text)
- [Why do transformers parallelize better than RNNs?](llm/transformer-basics.md#why-do-transformers-parallelize-better-than-rnns)
- [How do LLMs differ from traditional statistical language models?](llm/transformer-basics.md#how-do-llms-differ-from-traditional-statistical-language-models)
- [Where does the transformer architecture reach its limits in LLMs?](llm/transformer-basics.md#where-does-the-transformer-architecture-reach-its-limits-in-llms) ○
- [What does the flow of attention across heads and layers tell us?](llm/transformer-basics.md#what-does-the-flow-of-attention-across-heads-and-layers-tell-us) ○
- [How could capsule networks be combined with LLMs?](llm/transformer-basics.md#how-could-capsule-networks-be-combined-with-llms) ○

</details>

### LLM agents

<details><summary>Agent architecture (9)</summary>

- [Which parts make up an agent system, and how do they connect?](llm-agents/architecture.md#which-parts-make-up-an-agent-system-and-how-do-they-connect)
- [What does an agent harness do?](llm-agents/architecture.md#what-does-an-agent-harness-do)
- [How do you choose an agent architecture?](llm-agents/architecture.md#how-do-you-choose-an-agent-architecture)
- [Where do you keep the state of an agent?](llm-agents/architecture.md#where-do-you-keep-the-state-of-an-agent)
- [Should an agent run in the request, stream, or work in the background?](llm-agents/architecture.md#should-an-agent-run-in-the-request-stream-or-work-in-the-background)
- [How do you route between models and fall back when one fails?](llm-agents/architecture.md#how-do-you-route-between-models-and-fall-back-when-one-fails)
- [How do you keep customers apart in an agent that serves many of them?](llm-agents/architecture.md#how-do-you-keep-customers-apart-in-an-agent-that-serves-many-of-them)
- [Do you build on an agent framework or write the loop yourself?](llm-agents/architecture.md#do-you-build-on-an-agent-framework-or-write-the-loop-yourself)
- [How do you version and roll out changes to prompts, tools and models?](llm-agents/architecture.md#how-do-you-version-and-roll-out-changes-to-prompts-tools-and-models)

</details>

<details><summary>Agent basics and planning (6)</summary>

- [What is an LLM agent, and how is it different from a workflow?](llm-agents/basics-and-planning.md#what-is-an-llm-agent-and-how-is-it-different-from-a-workflow)
- [How does the agent loop work, and when does it stop?](llm-agents/basics-and-planning.md#how-does-the-agent-loop-work-and-when-does-it-stop)
- [Which workflow patterns should you know before building an agent?](llm-agents/basics-and-planning.md#which-workflow-patterns-should-you-know-before-building-an-agent)
- [What is ReAct?](llm-agents/basics-and-planning.md#what-is-react)
- [Should an agent plan first or decide step by step?](llm-agents/basics-and-planning.md#should-an-agent-plan-first-or-decide-step-by-step)
- [Does it help when an agent criticizes its own work?](llm-agents/basics-and-planning.md#does-it-help-when-an-agent-criticizes-its-own-work)

</details>

<details><summary>Agent coding tasks (5)</summary>

- [Write a tool-calling agent loop](llm-agents/coding-tasks.md#write-a-tool-calling-agent-loop)
- [Validate tool arguments against a schema](llm-agents/coding-tasks.md#validate-tool-arguments-against-a-schema)
- [Retry a call with exponential backoff and jitter](llm-agents/coding-tasks.md#retry-a-call-with-exponential-backoff-and-jitter)
- [Write a small BM25 retriever and merge two rankings](llm-agents/coding-tasks.md#write-a-small-bm25-retriever-and-merge-two-rankings)
- [Trim a conversation to a token budget](llm-agents/coding-tasks.md#trim-a-conversation-to-a-token-budget)

</details>

<details><summary>Evaluation and tracing (4)</summary>

- [How do you evaluate an agent?](llm-agents/evaluation-and-tracing.md#how-do-you-evaluate-an-agent)
- [What do pass@k and pass^k measure?](llm-agents/evaluation-and-tracing.md#what-do-passk-and-passk-measure)
- [Which agent benchmarks should you know, and what are their limits?](llm-agents/evaluation-and-tracing.md#which-agent-benchmarks-should-you-know-and-what-are-their-limits)
- [What do you log so that you can debug an agent?](llm-agents/evaluation-and-tracing.md#what-do-you-log-so-that-you-can-debug-an-agent)

</details>

<details><summary>Memory and context (4)</summary>

- [What is context engineering?](llm-agents/memory-and-context.md#what-is-context-engineering)
- [The conversation no longer fits the context window. What are the options?](llm-agents/memory-and-context.md#the-conversation-no-longer-fits-the-context-window-what-are-the-options)
- [Which kinds of memory does an agent need, and how do you build them?](llm-agents/memory-and-context.md#which-kinds-of-memory-does-an-agent-need-and-how-do-you-build-them)
- [How does an agent work for hours, over many context windows?](llm-agents/memory-and-context.md#how-does-an-agent-work-for-hours-over-many-context-windows)

</details>

<details><summary>Multi-agent systems (4)</summary>

- [When do several agents work better than one?](llm-agents/multi-agent.md#when-do-several-agents-work-better-than-one)
- [How can agents be organized, and what is a handoff?](llm-agents/multi-agent.md#how-can-agents-be-organized-and-what-is-a-handoff)
- [Why do multi-agent systems fail?](llm-agents/multi-agent.md#why-do-multi-agent-systems-fail)
- [What is the A2A protocol, and how does it relate to MCP?](llm-agents/multi-agent.md#what-is-the-a2a-protocol-and-how-does-it-relate-to-mcp)

</details>

<details><summary>Agents in production (4)</summary>

- [An agent is too slow and too expensive. What do you do?](llm-agents/production.md#an-agent-is-too-slow-and-too-expensive-what-do-you-do)
- [What is prompt caching, and what keeps the hit rate high?](llm-agents/production.md#what-is-prompt-caching-and-what-keeps-the-hit-rate-high)
- [How do you handle failures in an agent?](llm-agents/production.md#how-do-you-handle-failures-in-an-agent)
- [The server restarts in the middle of a run. How does the agent continue?](llm-agents/production.md#the-server-restarts-in-the-middle-of-a-run-how-does-the-agent-continue)

</details>

<details><summary>Retrieval and agentic RAG (4)</summary>

- [What is agentic RAG, and when is it better than classic RAG?](llm-agents/retrieval.md#what-is-agentic-rag-and-when-is-it-better-than-classic-rag)
- [How do you build a good retrieval step?](llm-agents/retrieval.md#how-do-you-build-a-good-retrieval-step)
- [How do you debug and measure a RAG system?](llm-agents/retrieval.md#how-do-you-debug-and-measure-a-rag-system)
- [How do you answer questions that need several documents?](llm-agents/retrieval.md#how-do-you-answer-questions-that-need-several-documents)

</details>

<details><summary>Safety (4)</summary>

- [How do you protect an agent from prompt injection?](llm-agents/safety.md#how-do-you-protect-an-agent-from-prompt-injection)
- [What are guardrails, and where do you put them?](llm-agents/safety.md#what-are-guardrails-and-where-do-you-put-them)
- [When should an agent ask a person before it acts?](llm-agents/safety.md#when-should-an-agent-ask-a-person-before-it-acts)
- [How do you run code written by an agent safely?](llm-agents/safety.md#how-do-you-run-code-written-by-an-agent-safely)

</details>

<details><summary>Agent system design (9)</summary>

- [Design a customer support agent that can take actions](llm-agents/system-design.md#design-a-customer-support-agent-that-can-take-actions)
- [Design a deep research agent that writes a report with sources](llm-agents/system-design.md#design-a-deep-research-agent-that-writes-a-report-with-sources)
- [Design a coding agent that fixes issues in a repository](llm-agents/system-design.md#design-a-coding-agent-that-fixes-issues-in-a-repository)
- [Design an agent that answers business questions from a database](llm-agents/system-design.md#design-an-agent-that-answers-business-questions-from-a-database)
- [Design a voice agent that books appointments by phone](llm-agents/system-design.md#design-a-voice-agent-that-books-appointments-by-phone)
- [Design an agent that uses a computer through its screen](llm-agents/system-design.md#design-an-agent-that-uses-a-computer-through-its-screen)
- [Design a memory service for millions of users](llm-agents/system-design.md#design-a-memory-service-for-millions-of-users)
- [Design an enterprise search assistant that respects access rights](llm-agents/system-design.md#design-an-enterprise-search-assistant-that-respects-access-rights)
- [Design an evaluation platform for agents](llm-agents/system-design.md#design-an-evaluation-platform-for-agents)

</details>

<details><summary>Tools and MCP (7)</summary>

- [What happens when an LLM calls a tool?](llm-agents/tools-and-mcp.md#what-happens-when-an-llm-calls-a-tool)
- [How do you design a good tool for an agent?](llm-agents/tools-and-mcp.md#how-do-you-design-a-good-tool-for-an-agent)
- [An agent has hundreds of tools and picks the wrong one. What do you do?](llm-agents/tools-and-mcp.md#an-agent-has-hundreds-of-tools-and-picks-the-wrong-one-what-do-you-do)
- [Structured output or tool calling: how do they differ?](llm-agents/tools-and-mcp.md#structured-output-or-tool-calling-how-do-they-differ)
- [What is the Model Context Protocol, and when would you use it?](llm-agents/tools-and-mcp.md#what-is-the-model-context-protocol-and-when-would-you-use-it)
- [What are the main security risks of MCP servers?](llm-agents/tools-and-mcp.md#what-are-the-main-security-risks-of-mcp-servers)
- [What are agent skills, and how do they differ from tools?](llm-agents/tools-and-mcp.md#what-are-agent-skills-and-how-do-they-differ-from-tools)

</details>
<!-- index:end -->

## Contribute

Answer a question marked ○, add one you found, or fix a mistake: see [CONTRIBUTING.md](CONTRIBUTING.md) and the [roadmap](ROADMAP.md). Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). If the repo helps you, a star helps others find it.

## Credits

| Project | Author | License | Used for | What we changed |
| --- | --- | --- | --- | --- |
| [MLQuestions](https://github.com/andrewekhalel/MLQuestions) | andrewekhalel | No license | List of questions in `machine-learning/` and `nlp/`, one question in `statistics/` | Questions reworded and regrouped, all answers written new |
| [llms-interview-questions](https://github.com/Devinterview-io/llms-interview-questions) | Devinterview-io | No license | List of questions in `llm/` | Questions reworded and regrouped, answers written new, some left open |
| [ai-engineering-interview-questions](https://github.com/amitshekhariitbhu/ai-engineering-interview-questions) | amitshekhariitbhu | Apache-2.0 | Choice of topics in `llm-agents/` | Questions reworded, all answers written new |
| [Contributor Covenant 2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct.html) | Coraline Ada Ehmke, Organization for Ethical Source | CC BY 4.0 | `CODE_OF_CONDUCT.md` | Only the contact line |
| [LeetCode](https://leetcode.com) | LeetCode | Proprietary | Problem names and links in `coding/` | Summaries, examples, notes and code are our own |

The notes were written with the help of AI tools. The solutions are tested, the code in the pattern guides is not. If you find a mistake, please open an issue.

Created by [Iris Ma](https://github.com/irisma00).

## License

Copyright (C) 2026 Iris Ma and contributors. Notes and code are under the [GNU General Public License v3.0](LICENSE).
