# 3. Longest Substring Without Repeating Characters
<!-- id: lc-3 | difficulty: Medium | related: lc-424, lc-904, lc-713, lc-217 -->

## Problem

Given a string, return the length of the longest contiguous part in which no character appears twice. [Full problem on LeetCode](https://leetcode.com/problems/longest-substring-without-repeating-characters/).

Example: `"window"` gives 5, for `"windo"` or `"indow"`.

Limits: 0 to 10⁵ characters: letters, digits, symbols and spaces.

## Ask first

| Question | Why it matters |
|---|---|
| Can the string be empty? | Yes, return 0. |
| Contiguous part? | Yes. Skipping characters is not allowed. |
| Are `a` and `A` different? | Yes. |
| Which characters can appear? | With ASCII only, an array of 128 positions can replace the hash map. |
| Length or the text itself? | Length. For the text, also store where the best window starts. |

10⁵ characters rule out O(n²), so aim for O(n).

## Key idea

Keep a window `[left, right]` without repeats. Move `right` one step at a time. If the new character is already in the window, move `left` just past its last copy.

`left` never has to move back. If a window that starts at `left` has a repeat, then a window that starts earlier and ends at the same place has it too.

## Approaches

Code: [`longest_substring.py`](longest_substring.py). Here k is the size of the alphabet.

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `length_of_longest_substring_brute` | Extend from every start until a repeat | O(n²) | O(n), for the slice |
| `length_of_longest_substring` | Sliding window with the last position of each character | O(n) | O(min(n, k)) |

A simpler window keeps a set and moves `left` one step at a time until the repeat is gone. It is also O(n), because `left` moves at most n times in total. The map version jumps directly.

## Pitfalls

- **Jumping to the old copy, not past it.** With `left = last_seen[ch]` the old copy is still inside. It must be `last_seen[ch] + 1`.
- **Reacting to copies outside the window.** In `"abba"`, the last `a` was seen at position 0, but `left` is already 2. Without the test `>= left`, `left` would jump back to 1. The window would be `"bba"` with length 3. The correct answer is 2.
- **Reading `left` after the loop to rebuild the text.** By then it has moved on. Store the start when the best length changes.

## Follow-ups

- **When does a sliding window work in general?** For contiguous parts, when making a valid window smaller keeps it valid. Then `left` only moves forward.

## Mock interview

**Interviewer:** I give you a string. How long is its longest contiguous part in which no character appears twice?

**Candidate:** Can the string be empty?

**Interviewer:** Yes. Return 0 in that case.

**Candidate:** Is `a` different from `A`?

**Interviewer:** Yes.

**Candidate:** And a substring is contiguous. So for `"window"` the answer is 5, for `"windo"` or `"indow"`?

**Interviewer:** Right.

**Candidate:** Which characters can appear, and how long is the string?

**Interviewer:** Letters, digits, symbols and spaces. Up to 100,000 characters.

**Candidate:** With 100,000 characters, O(n²) could mean 10¹⁰ steps, so I want O(n). Do you need only the length?

**Interviewer:** Only the length.

**Candidate:** I start with a brute force. For each start position, I extend to the right and put characters in a set. At the first repeat I stop and note the length. In the worst case that is O(n²).

**Interviewer:** Show it on `"window"`.

**Candidate:** From position 0 I collect w, i, n, d, o and stop at the second w: length 5. From position 1 I collect i, n, d, o, w and reach the end: length 5 again. All later starts are shorter. The answer is 5.

**Interviewer:** Where is the waste?

**Candidate:** After the first round I already know that `"indo"` has no repeats, but I check it again from position 1. I can keep one window and slide it. The right end moves one step at a time. When the new character is already in the window, I move the left end just past the old copy. The left end never has to go back.

To find the old copy quickly, I store the last position of each character in a map.

**Interviewer:** So whenever you have seen the character before, you jump?

**Candidate:** Only if the old copy is still inside the window. Take `"abba"`. At the second b, the left end moves to position 2. Then comes a, which I last saw at position 0. That copy is already outside. If I jumped to position 1, the left end would move back, and the window `"bba"` would contain two b's. So I compare the old position with the left end first.

**Interviewer:** Good. Code it.

**Candidate:**

```python
def length_of_longest_substring(s):
    last_seen = {}
    left = best = 0
    for right, ch in enumerate(s):
        # ignore copies that already left the window
        if last_seen.get(ch, -1) >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best
```

For a character that I have never seen, `get` returns -1, which is always smaller than `left`.

**Interviewer:** Trace `"window"` and `"abba"`.

**Candidate:** First `"window"`.

| right | character | last seen | left | window | best |
|---|---|---|---|---|---|
| 0 | w | never | 0 | `"w"` | 1 |
| 1 | i | never | 0 | `"wi"` | 2 |
| 2 | n | never | 0 | `"win"` | 3 |
| 3 | d | never | 0 | `"wind"` | 4 |
| 4 | o | never | 0 | `"windo"` | 5 |
| 5 | w | 0, inside | 1 | `"indow"` | 5 |

Then `"abba"`.

| right | character | last seen | left | window | best |
|---|---|---|---|---|---|
| 0 | a | never | 0 | `"a"` | 1 |
| 1 | b | never | 0 | `"ab"` | 2 |
| 2 | b | 1, inside | 2 | `"b"` | 2 |
| 3 | a | 0, outside | 2 | `"ba"` | 2 |

The results are 5 and 2.

**Interviewer:** Other cases?

**Candidate:** The empty string: the loop does not run, so 0. `"zzzz"`: the left end follows the right end, so 1. All different characters: the window never shrinks, so the answer is n. Spaces and symbols are ordinary characters, so `"a b!a"` gives 4.

**Interviewer:** Complexity?

**Candidate:** O(n) time, because each character is handled once with O(1) average work. The map holds at most one entry per distinct character, so the space is O(min(n, k)) for an alphabet of size k. For ASCII I could use an array of 128 positions. That has the same bound and avoids hashing.

**Interviewer:** What if I want the substring, not the length?

**Candidate:** I also store where the best window starts.

```python
def longest_unique_substring(s):
    last_seen = {}
    left = best = best_start = 0
    for right, ch in enumerate(s):
        if last_seen.get(ch, -1) >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        if right - left + 1 > best:
            best = right - left + 1
            best_start = left
    return s[best_start:best_start + best]
```

I must store it at the moment when the best length changes. After the loop, `left` may belong to another window. With the strict comparison I return the first of several equal results, so `"windo"`.

**Interviewer:** And if the characters arrive as a stream?

**Candidate:** The length version works as it is. It reads each character once and never looks back into the string. It needs only the last position of each character. After each character I can report the best length so far.

**Interviewer:** How would you change it to allow at most two distinct characters in the window?

**Candidate:** I would keep a count for each character in the window. After adding the new one, while the map has more than two characters, I lower the count of the character at the left end, delete it at zero, and move the left end. It is the same pattern with a different rule for a valid window, and still O(n). For at most k distinct characters, only the 2 changes to k.

**Interviewer:** Well done.
