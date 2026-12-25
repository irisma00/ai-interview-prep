# General patterns

Four tools that come back in many tasks: a counter, a stack, a halving search and nested loops over matrices. For lookups with a dictionary, see [Two Sum](../coding/arrays-and-hashing/0001-two-sum/). Code: [`general_patterns.py`](general_patterns.py).

## Where does a value first occur in a sorted list?
<!-- id: dc-binary-search | related: lc-35, lc-4, lc-410 -->

**Task:** A sorted list may contain repeats. Find where the target first occurs. Return -1 if it is not there.

```python
def find_first(values, target):
    # the answer is in values[low:high], or low is the end
    low, high = 0, len(values)
    while low < high:
        middle = (low + high) // 2
        if values[middle] < target:
            low = middle + 1
        else:
            high = middle
    return low if low < len(values) and values[low] == target else -1
```

```pycon
>>> ages = [2, 4, 4, 4, 9, 12]
>>> find_first(ages, 4), find_first(ages, 12)
(1, 5)
>>> find_first(ages, 5), find_first(ages, 20)
(-1, -1)
```

**How it works:** The loop does not look for the target. It looks for the border between "smaller than the target" and "not smaller". If the middle value is smaller, the border is to its right. Otherwise it is at the middle or to its left. When `low` and `high` meet, that is the border, and one comparison tells if the target stands there. The range halves each time: O(log n).

**Edge cases:**
- `high` starts at `len(values)`, one past the end, because the border can be there. Before reading `values[low]`, check that `low` is a valid index.
- `high = middle - 1` would be wrong here: the middle itself may be the first match.
- On an unsorted list the function returns something without complaint. Checking the order costs O(n) and would cancel the gain.

**Follow-ups:**
- *How do you count how often the target occurs?* Find the first value that is not below it and the first value that is above it. The difference is the count. In Python: `bisect_right(ages, 4) - bisect_left(ages, 4)`.
- *Where can you use this without a list?* Wherever an answer switches once from no to yes: the smallest number of servers that handles a load, or the first bad version of a program.
- *When is a dictionary better?* For exact lookups in data that stays in memory. Binary search also answers "the next larger value" and "how many are below".

**Mock interview:**

**Interviewer:** A sorted list of ages with repeats. Where does age 4 start?

**Candidate:** I could scan from the left, but the order allows a binary search. I look for the first value that is not smaller than 4.

**Interviewer:** Run it on 2, 4, 4, 4, 9, 12.

**Candidate:** `low` is 0 and `high` is 6. The middle is 3, with value 4. That is not smaller, so `high` becomes 3. The middle is 1, again 4, so `high` is 1. The middle is 0, with value 2, which is smaller, so `low` is 1. They meet at index 1, and the value there is 4.

**Interviewer:** You saw a 4 in the first step. Why not stop?

**Candidate:** It could have been any of the 4s. If I stopped and walked left, a list full of 4s would cost O(n). By going on, I stay at O(log n).

**Interviewer:** And for 20?

**Candidate:** Every value is smaller, so `low` moves to 6, the end. I check that before I read the list, and return -1.

**Interviewer:** How many comparisons for a billion entries?

**Candidate:** About 30, plus the last one, because 2 to the power 30 is just above a billion.

## How do you point to the first wrong bracket in a text?
<!-- id: dc-balanced-brackets | related: lc-20, lc-678 -->

**Task:** Decide if round, square and curly brackets in a text match. If not, return the position of the problem.

```python
CLOSER = {"(": ")", "[": "]", "{": "}"}


def bracket_error(text):
    """Return the index of the first bracket that breaks the rules, or None."""
    # (closer we need, index of its opener)
    waiting = []
    for i, char in enumerate(text):
        if char in CLOSER:
            waiting.append((CLOSER[char], i))
        elif char in CLOSER.values():
            if not waiting or waiting.pop()[0] != char:
                return i
    return waiting[0][1] if waiting else None


def is_balanced(text):
    return bracket_error(text) is None
```

```pycon
>>> is_balanced("f(a[0], {b})")
True
>>> bracket_error("(a[0)]"), bracket_error("x)"), bracket_error("{(a)")
(4, 1, 0)
```

**How it works:** For each opener, note the closer that must follow, and put it on a stack. The most recent opener has to be closed first, so each closer in the text must equal the note on top. If notes are left at the end, those openers were never closed, and the function reports the first of them. The text is read once, O(n), and the stack is as large as the deepest nesting.

**Edge cases:**
- A closer with nothing open: the empty stack must be checked before `pop`.
- Text without brackets, also the empty text, is fine.
- Compare the result with `None`. Position 0 is a real error position and counts as false in an `if`.

**Follow-ups:**
- *Can you do it with three counters?* No. In `(a[0)]` each type is opened once and closed once, but they cross. Counters do not see the order.
- *When is one counter enough?* With a single bracket type. It must never go below 0 and must end at 0.
- *What would a real code editor add?* It skips brackets inside strings and comments.

**Mock interview:**

**Interviewer:** An editor should mark the first wrong bracket. Write the check.

**Candidate:** Which brackets, and what should I return if all is well?

**Interviewer:** The three usual kinds. Return `None` if there is no error.

**Candidate:** I use a stack. For an opener I push the closer I now expect, along with its position. For a closer I pop and compare. If they differ, or if nothing was open, I return the current position.

**Interviewer:** Try `(a[0)]`.

**Candidate:** The round opener: I expect `)`. The square one: I now expect `]` first. Then `)` comes at position 4. It does not match, so I return 4.

**Interviewer:** And `{(a)`?

**Candidate:** The round pair is fine. At the end the stack still holds the note from position 0, so I return 0. A caller must not write `if bracket_error(text)`, because 0 would look like "no error". `is None` is the safe test.

**Interviewer:** The file has 10 GB.

**Candidate:** I read it in pieces. The state is only the stack, so memory depends on the nesting depth and not on the file size.

## How do you rank words by how often they occur?
<!-- id: dc-top-k-words | related: lc-347, lc-1, dc-mode, dc-group-mean -->

**Task:** Return the k most frequent words with their counts. Ignore case and punctuation. On a tie, the word that comes first in the alphabet wins.

```python
import re
from collections import Counter


def top_words(text, k):
    tally = Counter(re.findall(r"\w+", text.lower()))
    ranking = sorted(tally, key=lambda word: (-tally[word], word))
    return [(word, tally[word]) for word in ranking[:k]]
```

```pycon
>>> top_words("Tea or coffee? Coffee first, tea later. More coffee!", 3)
[('coffee', 3), ('tea', 2), ('first', 1)]
```

**How it works:** `\w+` picks runs of letters, digits and underscores, so "coffee?" and "coffee!" become the same word. Count them, then sort the distinct words by two things: the negative count, so large counts come first, and the word itself. For n words with u distinct ones, that is O(n + u log u).

**Edge cases:**
- `\w+` splits "don't" into "don" and "t". Decide what a word is before you count.
- Fewer than k distinct words: the slice returns what there is.
- `lower()` is enough for English. For comparing words in many languages, `casefold()` is safer.

**Follow-ups:**
- *You only need the top 10 of 5 million distinct words. Do you sort all?* No. `heapq.nsmallest(10, tally, key=...)` keeps 10 candidates while it reads: O(u log 10).
- *Does `Counter.most_common(k)` do the same?* Almost. It breaks ties by first appearance, not by the alphabet.
- *The top words are "or" and "the". What now?* Drop very common words with a list, or weight counts with TF-IDF, which favors words that are typical for one document.

**Mock interview:**

**Interviewer:** What do people write about most? Give me the top words of these comments.

**Candidate:** Should "Coffee" and "coffee!" count as one word? And what do we do with ties?

**Interviewer:** Yes, one word. Alphabetical order for ties.

**Candidate:** I lowercase the text, extract the words with a regular expression, and count them. Then I sort by count from high to low, and by word within equal counts.

**Interviewer:** How do you sort one part down and the other up?

**Candidate:** The key is a pair: minus the count, then the word. Python compares the first parts, and looks at the second only if they are equal.

**Interviewer:** What comes out for the sentence about tea and coffee?

**Candidate:** Coffee 3 times, tea twice, and then four words with one each. For k = 3 the third is "first", ahead of "later", "more" and "or".

**Interviewer:** The comments arrive as an endless stream.

**Candidate:** The counter grows with the number of distinct words, and that can become a lot over months. If approximate counts are enough, I would use a count-min sketch with a small heap of the current leaders. Or I count per day and merge the days I need.

## How do you multiply tables of numbers, row by row?
<!-- id: dc-matmul | related: dc-cosine, dc-fit-line -->

**Task:** Multiply two matrices that are stored as lists of rows.

```python
def matmul(left, right):
    inner = len(right)
    if not left or not right or any(len(row) != inner for row in left):
        raise ValueError("each row of left needs one value per row of right")
    width = len(right[0])
    product = []
    for row in left:
        out = [0] * width
        for weight, right_row in zip(row, right):
            for j in range(width):
                out[j] += weight * right_row[j]
        product.append(out)
    return product
```

```pycon
>>> prices = [[2, 0, 1], [1, 3, -1]]
>>> amounts = [[1, 2], [0, 1], [4, -2]]
>>> matmul(prices, amounts)
[[6, 2], [-3, 7]]
```

**How it works:** Row i of the result is a weighted sum of the rows of `right`, with the weights in row i of `left`. The first row here is 2 * (1, 2) + 0 * (0, 1) + 1 * (4, -2) = (6, 2). This gives the same numbers as "row times column", in another loop order. For shapes (n, m) and (m, p) it takes n * m * p multiplications.

**Edge cases:**
- The width of `left` must equal the height of `right`. Check each row, since lists of lists can be ragged.
- Create a fresh `out` list for each row. If all result rows were the same list object, which is what `[[0] * width] * n` gives, a write to one row would change all of them.
- Swapping the factors changes the result, and often the shapes do not even fit.

**Follow-ups:**
- *Why this loop order?* The inner loop walks along rows. In languages with flat arrays, neighboring values are then already in the CPU cache.
- *How do you swap rows and columns?* `zip(*matrix)` hands out the first items of all rows, then the second items, and so on:

```python
def transpose(matrix):
    return [list(column) for column in zip(*matrix)]
```

```pycon
>>> transpose(prices)
[[2, 1], [0, 3], [1, -1]]
```

- *What does NumPy do better?* `left @ right` runs compiled code that works on blocks that fit the cache, with vector instructions and often several threads.

**Mock interview:**

**Interviewer:** Multiply a 2 by 3 matrix with a 3 by 2 matrix, both given as lists of rows.

**Candidate:** The inner sizes match, 3 and 3, so the result is 2 by 2. I check that in the code and raise an error otherwise.

**Interviewer:** How do you organize the loops?

**Candidate:** For each row on the left, I start with a row of zeros. Then I go through its weights, and for each weight I add that multiple of the matching right row.

**Interviewer:** Give me the second row of the example.

**Candidate:** The weights are 1, 3 and -1. So (1, 2) plus 3 times (0, 1) minus (4, -2). That is 1 + 0 - 4 = -3 and 2 + 3 + 2 = 7.

**Interviewer:** What would you test besides that?

**Candidate:** Multiplying by the identity matrix returns the same matrix. Shapes that do not fit raise an error. And I use shapes with three different sizes, because square examples can pass with swapped indices.

**Interviewer:** I need A times B times a vector, all of size 1,000.

**Candidate:** I multiply from the right. B times the vector takes a million steps, and A times that takes another million. A times B first would take a billion steps for the same result.
