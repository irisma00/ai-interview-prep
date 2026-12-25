# 242. Valid Anagram
<!-- id: lc-242 | difficulty: Easy | related: lc-49, lc-217, lc-3 -->

## Problem

Given two strings `s` and `t`, decide whether `t` uses exactly the letters of `s`, each the same number of times. [Full problem on LeetCode](https://leetcode.com/problems/valid-anagram/).

Example: `"listen"` and `"silent"` give `True`. `"aab"` and `"abb"` give `False`.

Limits: up to 5 × 10⁴ lowercase letters per string. A bonus question asks about Unicode input.

## Ask first

| Question | Why it matters |
|---|---|
| Which characters can appear? | With only a to z, 26 counters are enough. |
| Can the lengths differ? | Yes. Then the answer is `False` at once. |
| Do case, spaces and punctuation count? | Decides whether the text must be cleaned first. |
| Is a string an anagram of itself? | Yes here. Some word games say no. |

## Key idea

Order does not matter, only counts do. Count each letter up for `s` and down for `t`. If a counter drops below zero, `t` has too many of that letter.

**Why no final check for zeros is needed.** Both strings have the same length, so all counters add up to 0 at the end. If none of them is negative, all must be 0. This argument needs the length check at the start.

## Approaches

Code: [`valid_anagram.py`](valid_anagram.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `is_anagram_brute` | Find and remove each letter of `s` in a copy of `t` | O(n²) | O(n) |
| `is_anagram_sort` | Compare the sorted letters | O(n log n) | O(n) |
| `is_anagram_counter` | Compare two hash maps of counts | O(n) | O(k) for k distinct characters |
| `is_anagram` | One array with 26 counters | O(n) | O(1) |

The brute force needs up to 2.5 × 10⁹ steps for 50,000 letters. The counter array is the best choice for a to z, and `Counter` for any other alphabet.

## Pitfalls

- **Comparing `set(s) == set(t)`.** It ignores the counts, so `"aab"` and `"abb"` look equal.
- **Dropping the length check in `is_anagram`.** Then `"ab"` and `"a"` would return `True`, because no counter goes negative.
- **Claiming O(1) space for sorting.** Python strings are immutable, and `sorted` builds new lists.
- **Checking the length before Unicode normalization.** The same text can have different lengths before it.

## Follow-ups

- **Strings too large for memory?** Read them in chunks and update the counters. The memory depends only on the alphabet.
- **Find all anagrams of a pattern inside a text?** Slide a window with the length of the pattern and update the counters by one letter in and one letter out.

## Mock interview

**Interviewer:** Given two strings, return true if the second is an anagram of the first.

**Candidate:** So the second string must use exactly the same characters with the same counts, in any order. `"listen"` and `"silent"` is true. `"aab"` and `"abb"` is false, because the counts differ.

**Interviewer:** Yes.

**Candidate:** Which characters can appear? Only lowercase letters, or also spaces and Unicode?

**Interviewer:** Only lowercase a to z.

**Candidate:** Can the lengths differ?

**Interviewer:** They can.

**Candidate:** Then I can return false right away in that case. Is a string an anagram of itself?

**Interviewer:** Yes.

**Candidate:** And how long can they be?

**Interviewer:** Up to 50,000 characters.

**Candidate:** The direct solution takes each character of `s`, looks for it in a copy of `t`, and removes it. If one is missing, the answer is false. Searching and removing are O(n) each, so the total is O(n²). For 50,000 characters that is up to 2.5 billion steps, which is too slow.

**Interviewer:** What is next?

**Candidate:** Two anagrams are equal after sorting. So I can compare the sorted letters. That is O(n log n) time and O(n) space, because `sorted` creates new lists.

**Interviewer:** Can you do it in linear time?

**Candidate:** Yes. I only need the number of times each letter appears. With 26 letters, a small array of counters is enough. I count up for `s` and down for `t`. That is O(n) time and O(1) extra space.

**Interviewer:** Code that one.

**Candidate:**

```python
def is_anagram(s, t):
    if len(s) != len(t):
        return False
    counts = [0] * 26
    for ch in s:
        counts[ord(ch) - ord("a")] += 1
    for ch in t:
        i = ord(ch) - ord("a")
        counts[i] -= 1
        if counts[i] < 0:
            return False
    return True
```

`ord(ch) - ord("a")` gives a position from 0 to 25. If a counter falls below zero, `t` has more of that letter than `s`, and I can stop.

**Interviewer:** You never check that all counters are zero at the end. Is that a bug?

**Candidate:** No. The strings have the same length, so I add and subtract the same number of times, and the counters sum to zero. If none is negative and the sum is zero, each one is zero. This depends on the length check. Without it, `"ab"` and `"a"` would return true.

**Interviewer:** Run through two examples.

**Candidate:** First `"aab"` and `"abb"`. After counting `s`: a is 2, b is 1.

| letter of t | counters after | result |
|---|---|---|
| a | a = 1, b = 1 | continue |
| b | a = 1, b = 0 | continue |
| b | a = 1, b = -1 | negative, return `False` |

Then `"listen"` and `"silent"`. Counting `s` gives one each of l, i, s, t, e, n. The letters s, i, l, e, n, t each bring one counter down to 0. None goes below, so I return `True`.

**Interviewer:** What other cases would you test?

**Candidate:** Different lengths, which use the early exit. One equal letter, `"a"` and `"a"`. Two empty strings, which return true. And the `"aab"` case is important, because comparing sets would get it wrong.

**Interviewer:** Complexity?

**Candidate:** O(n) time for two passes. O(1) extra space, because the array always has 26 slots.

**Interviewer:** What if the input can be any Unicode text?

**Candidate:** Then I replace the array with a hash map, for example `Counter(s) == Counter(t)`. The time stays O(n), and the space is O(k) for k distinct characters.

There are also questions of correctness. The letter é can be stored as one code point, or as e plus a combining accent. They look the same but count differently. So I would normalize both strings first and compare lengths only after that:

```python
import unicodedata
from collections import Counter


def is_anagram_unicode(s, t):
    s = unicodedata.normalize("NFC", s)
    t = unicodedata.normalize("NFC", t)
    return Counter(s) == Counter(t)
```

Some visible characters, such as family emoji, consist of several code points. If users should see them as one unit, I would split the text into grapheme clusters. For comparison without case I would use `casefold`. I would ask which of these the product needs.

**Interviewer:** Now one string must be checked against millions of candidates.

**Candidate:** I compute a key for the string once, either the tuple of 26 counts or the sorted letters, and compare it with the key of each candidate. If the candidates are known in advance, I group them in a hash map by key. Then finding all anagrams of a string is one lookup.

**Interviewer:** That is all I wanted to see.
