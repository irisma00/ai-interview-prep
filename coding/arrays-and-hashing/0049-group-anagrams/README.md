# 49. Group Anagrams
<!-- id: lc-49 | difficulty: Medium | related: lc-242, lc-347, lc-1 -->

## Problem

Given a list of words, put the words that are rearrangements of each other into one group. The order of groups and words does not matter. [Full problem on LeetCode](https://leetcode.com/problems/group-anagrams/).

Example: `["listen", "silent", "cat", "act", "dog"]` gives `[["listen", "silent"], ["cat", "act"], ["dog"]]`.

Limits: up to 10⁴ words, each with 0 to 100 lowercase letters.

## Ask first

| Question | Why it matters |
|---|---|
| Only lowercase a to z? | Then 26 counters describe a word. |
| Can a word be empty? | Yes. Its key must still be valid. |
| Can the same word appear twice? | Yes, and both copies stay in the output. A set as group would lose one. |
| Does the output order matter? | No. Otherwise we would need an extra sort. |

## Key idea

Two words are anagrams exactly when they have the same letters with the same counts. Compute one **key** per word that depends only on those counts. Group the words by key in a hash map.

Two keys work:

- the sorted letters: `"listen"` and `"silent"` both give `"eilnst"`,
- a tuple of 26 letter counts.

## Approaches

Code: [`group_anagrams.py`](group_anagrams.py). Here n is the number of words and k the length of the longest one.

| Approach | Time | Extra space |
|---|---|---|
| Compare every pair of words | O(n² × k) | O(n) |
| `group_anagrams_sorted_key` | O(n × k log k) | O(n × k) |
| `group_anagrams` | O(n × k) | O(n × k) with the output |

- **Pairs:** 10⁴ words give about 5 × 10⁷ pairs, each up to 100 steps. Too slow.
- **Sorted key:** short, and it works for any alphabet.
- **Count key:** optimal, because every character must be read at least once. It is limited to a to z.

In Python the sorted key can be just as fast for short words, because `sorted` runs in C and the counting loop does not. The count key wins only for much longer words, about 1,000 letters in our timing.

## Pitfalls

- **A list as dictionary key.** `sorted(word)` and `[0] * 26` are lists, and lists are not hashable. Use `"".join(...)` or `tuple(...)`.
- **Using `set(word)` as the key.** It loses the counts, so `"aab"` and `"abb"` would end up together.
- **Joining counts without a separator.** Counts 1, 11 and 11, 1 both become `"111"`. A tuple avoids this.
- **Returning `groups.values()`.** In Python 3 this is a view, not a list.

## Follow-ups

- **Can a product of primes be the key?** Yes, with one prime per letter, because factorizations are unique. The product gets very large, and it overflows in languages with fixed-size integers.

## Mock interview

**Interviewer:** Given a list of words, group the ones that are anagrams of each other.

**Candidate:** So two words belong together if one is a rearrangement of the other, like `"listen"` and `"silent"`. Are the characters only lowercase letters?

**Interviewer:** Yes.

**Candidate:** Can words be empty, and can the same word appear twice?

**Interviewer:** Both are possible. Keep the duplicates.

**Candidate:** Does the order of the groups, or of the words inside a group, matter?

**Interviewer:** No.

**Candidate:** How large is the input?

**Interviewer:** Up to ten thousand words with up to one hundred characters each.

**Candidate:** So at most one million characters in total. The simplest solution takes each word that has no group yet, compares it with all remaining words, and marks the matches. One comparison counts letters and costs O(k). There are about fifty million pairs, so in total it can be billions of steps. That is too slow.

**Interviewer:** What would you do instead?

**Candidate:** Comparing pairs is the expensive part. I want a key for each word, such that two words are anagrams exactly when their keys are equal. Then one pass with a hash map does the grouping. The sorted letters are such a key: `"listen"` and `"silent"` both become `"eilnst"`. That costs O(n × k log k).

**Interviewer:** Can you avoid the sort?

**Candidate:** Yes. There are only 26 letters, so I can use the 26 letter counts as the key. Building it is O(k) per word, so the total is O(n × k). I cannot do better, because I have to read every character.

**Interviewer:** Please code that.

**Candidate:**

```python
from collections import defaultdict


def group_anagrams(words):
    groups = defaultdict(list)
    for word in words:
        counts = [0] * 26
        for ch in word:
            counts[ord(ch) - ord("a")] += 1
        # a list is not hashable, a tuple is
        groups[tuple(counts)].append(word)
    return list(groups.values())
```

`ord(ch) - ord("a")` maps the letters to 0 to 25. The dictionary key must be hashable, so I turn the list into a tuple. At the end I return a real list and not a view.

**Interviewer:** Walk me through an example.

**Candidate:** `["listen", "silent", "cat", "act", "dog"]`.

| word | letters with count 1 | groups after |
|---|---|---|
| listen | e, i, l, n, s, t | [listen] |
| silent | the same six | [listen, silent] |
| cat | a, c, t | [listen, silent], [cat] |
| act | a, c, t | [listen, silent], [cat, act] |
| dog | d, g, o | [listen, silent], [cat, act], [dog] |

**Interviewer:** What else would you test?

**Candidate:** One empty word: its key is 26 zeros, and I return one group with the empty word. Two equal words, `["a", "a"]`: one group with two entries. `["aab", "abb"]`: the same letters with different counts, so two groups. That one catches a solution that uses the set of letters as the key.

**Interviewer:** Complexity?

**Candidate:** O(n × k) time. Strictly it is k plus 26 per word, because the tuple has 26 entries. The space is O(n × k) for the output, plus 26 numbers per group for the keys.

**Interviewer:** Which version would you use in real Python code?

**Candidate:** I would measure both. The count key has the better bound. But `sorted` runs in C, and for short words it may be as fast. The sorted key is also shorter and works for any alphabet.

**Interviewer:** What if the words can contain any Unicode character?

**Candidate:** Then 26 slots are not enough. I would use the sorted letters, or count with a `Counter` and use `tuple(sorted(Counter(word).items()))` as the key. That costs O(k + d log d) for d distinct characters.

**Interviewer:** And billions of words on many machines?

**Candidate:** Each machine emits pairs of key and word. All pairs with the same key go to the same machine, which collects the group. The risk is skew: one very common key can overload a machine. I would split such a key into parts and join them later. If only group sizes are needed, each machine can count first and send only the counts.

**Interviewer:** Could a hash collision put two different words into one group?

**Candidate:** Not here. The dictionary compares the full keys after hashing, so a collision only costs time. If I replaced the key with a 64-bit hash to save memory, a collision could merge groups, and I would have to verify them.

**Interviewer:** Great, thanks.
