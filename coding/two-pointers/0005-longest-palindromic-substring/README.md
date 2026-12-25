# 5. Longest Palindromic Substring
<!-- id: lc-5 | difficulty: Medium | related: lc-9, lc-3, lc-53 -->

## Problem

Given a string, return its longest contiguous part that reads the same in both directions. If several have the same length, any of them is fine. [Full problem on LeetCode](https://leetcode.com/problems/longest-palindromic-substring/).

Example: `"xnoony"` gives `"noon"`, and `"xracecary"` gives `"racecar"`.

Limits: 1 to 1000 letters and digits.

## Ask first

| Question | Why it matters |
|---|---|
| Contiguous part, or may I skip characters? | Contiguous. The version with skips is a different problem with a different solution. |
| Are upper and lower case different? | Yes here. |
| Return the text, its length, or its position? | The text. |
| How long can the input be? | 1000 characters, so O(n²) is about a million steps and fine. O(n³) is too slow. |

## Key idea

Remove the first and last character of a palindrome, and a palindrome remains. So every palindrome grows from its **center**, one layer at a time.

A string of length n has 2n - 1 centers:

- n characters, for odd lengths such as `"level"`,
- n - 1 gaps between characters, for even lengths such as `"noon"`.

Start at each center and expand while both ends match.

## Approaches

Code: [`longest_palindromic_substring.py`](longest_palindromic_substring.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `longest_palindrome_brute` | Check every substring, longest first | O(n³) | O(n) |
| `longest_palindrome_dp` | `s[i..j]` is a palindrome if its ends match and its inside is one | O(n²) | O(n²) |
| `longest_palindrome` | Expand around each center | O(n²) | O(1) |
| `longest_palindrome_manacher` | Reuse mirrored results inside a known palindrome | O(n) | O(n) |

**Expand around the center** has the same time bound as the table, needs no table, and stops early on most strings.

**Manacher's algorithm** in short:

1. Put `#` between all characters and at both ends. Every palindrome in the new string has odd length. `"noon"` becomes `"#n#o#o#n#"`.
2. Store a radius for each position. This radius equals the length of the palindrome in the original string.
3. Remember the palindrome that reaches farthest to the right. A position inside it has a mirror position on the left. Start with `min(right - i, radius[mirror])` and expand only from there.
4. Each successful comparison after that start moves the right border forward, and the border never moves back. So the total work is O(n).

## Pitfalls

- **Forgetting even lengths.** Expanding only from characters misses `"noon"`.
- **Off by one after expanding.** The loop ends one step too far on both sides, so the palindrome is `s[left + 1:right]`.
- **Comparing before checking bounds.** In Python, `s[-1]` is the last character and raises no error.
- **Wrong fill order in the table.** Cell (i, j) needs cell (i + 1, j - 1), so `i` must go downwards.
- **Missing cap in Manacher.** Without `right - i`, the mirrored radius can claim characters that were never compared.

## Mock interview

**Interviewer:** Given a string, return the longest palindromic substring.

**Candidate:** A substring is contiguous, so I may not skip characters?

**Interviewer:** Correct.

**Candidate:** For `"xnoony"` I would return `"noon"`. Is the comparison case-sensitive?

**Interviewer:** Yes.

**Candidate:** If there are several of the same length, may I return any of them? And do you want the text itself?

**Interviewer:** Any of them, as text.

**Candidate:** What are the limits?

**Interviewer:** Between 1 and 1000 characters, only letters and digits.

**Candidate:** Then O(n²) is about a million steps, which is fine. O(n³) is more than a hundred million, which is risky in Python.

**Interviewer:** What is your first idea?

**Candidate:** The brute force checks every substring. There are O(n²) of them, and each check costs O(n), so it is O(n³). It repeats work. If I already know that `"oo"` is a palindrome, then `"noon"` only needs one more comparison, of its two ends.

**Interviewer:** How can you use that?

**Candidate:** One way is a table. The part from i to j is a palindrome if its two ends match and the part from i + 1 to j - 1 is a palindrome. That is O(n²) time, but also O(n²) memory.

A simpler way is to start from the center. Every palindrome has one: a character for odd lengths, or the gap between two characters for even lengths. That gives 2n - 1 centers. From each one I expand while both ends match. It is also O(n²) in the worst case, with O(1) extra memory.

**Interviewer:** Why do you need the gaps?

**Candidate:** `"noon"` has no middle character. If I only started from characters, I would never find it.

**Interviewer:** Fine, code it.

**Candidate:** I write a helper that expands from a pair of positions and returns the range of the palindrome.

```python
def longest_palindrome(s):
    def expand(left, right):
        while left >= 0 and right < len(s) and s[left] == s[right]:
            left -= 1
            right += 1
        return left + 1, right  # the loop went one step too far on both sides

    start, end = 0, 0
    for i in range(len(s)):
        # odd, then even length
        for left, right in (expand(i, i), expand(i, i + 1)):
            if right - left > end - start:
                start, end = left, right
    return s[start:end]
```

When the loop stops, both positions are one step outside the palindrome. So it starts at `left + 1` and ends before `right`, which fits Python slices.

**Interviewer:** Why do you check the bounds first in the while condition?

**Candidate:** With `left = -1`, `s[left]` would read the last character and raise no error. The check on the left side stops that.

**Interviewer:** Walk through `"xnoony"`.

**Candidate:** The positions are x 0, n 1, o 2, o 3, n 4, y 5.

| i | odd center | even center | best |
|---|---|---|---|
| 0 | `"x"` | x and n differ, empty | `"x"` |
| 1 | `"n"` | n and o differ, empty | `"x"` |
| 2 | `"o"` | o and o match, n and n match, x and y differ: `"noon"` | `"noon"` |
| 3 | `"o"` | o and n differ, empty | `"noon"` |
| 4 | `"n"` | n and y differ, empty | `"noon"` |
| 5 | `"y"` | out of range, empty | `"noon"` |

At i = 2 the even call returns the range 1 to 5, so `s[1:5]` is `"noon"`. Shorter or equal results do not replace it, because the comparison is strict.

**Interviewer:** Other tests?

**Candidate:** A single character returns itself. `"aaaa"` returns the whole string and is the slowest kind of input. `"abba"` tests a palindrome over the whole string. `"xyabcba"` tests one at the end, where the bounds check stops the loop.

**Interviewer:** Complexity?

**Candidate:** There are 2n - 1 centers, and each expansion is at most O(n), so O(n²) time. The extra space is O(1), apart from the returned string. Most strings are faster, because expansions stop early.

**Interviewer:** Can you beat O(n²)?

**Candidate:** Yes, with Manacher's algorithm in O(n). I put a separator such as `#` between all characters and at both ends. The input has only letters and digits, so `#` is safe. Now every palindrome has odd length.

Then I go from left to right and store a radius for each position. I remember the palindrome that reaches farthest to the right. If my position is inside it, the mirror position on the left already has a radius. By symmetry I can start with that radius, but at most up to the right border, because beyond it nothing has been compared. I expand only past that point.

**Interviewer:** Why is that linear?

**Candidate:** Each successful comparison moves the right border forward, and the border never goes back. Each position has at most one failed comparison. So the total is O(n). For 1000 characters I would still use the simple version. For a million characters I would use Manacher.

**Interviewer:** Is there anything between O(n²) and O(n)?

**Candidate:** Yes, O(n log n). If there is a palindrome of length L, there is one of length L - 2, because I can cut both ends. So I can binary search on the length, separately for odd and even lengths, because `"aba"` has a palindrome of length 3 but none of length 2. To test one length, I compare hashes of each window in the string and in the reversed string. Hashes can collide, so Manacher is better if the answer must be certain.

**Interviewer:** What if I want the number of palindromic substrings?

**Candidate:** The same centers. Each successful step is one more palindrome, so I count steps and do not track the longest.

```python
def count_palindromes(s):
    count = 0
    for i in range(len(s)):
        for left, right in ((i, i), (i, i + 1)):
            while left >= 0 and right < len(s) and s[left] == s[right]:
                count += 1
                left -= 1
                right += 1
    return count
```

For `"noon"` this gives 6: four single letters, `"oo"`, and `"noon"`.

**Interviewer:** And the longest palindromic subsequence, where characters may be skipped?

**Candidate:** Centers no longer help. I would fill a table over ranges. If the two ends match, the result is the inner range plus 2. Otherwise it is the larger result of dropping the left or the right end. That is O(n²) time, and the space can be reduced to O(n) by keeping only the last rows.

**Interviewer:** Thank you, that was clear.
