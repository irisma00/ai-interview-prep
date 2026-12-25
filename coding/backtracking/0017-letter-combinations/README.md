# 17. Letter Combinations of a Phone Number
<!-- id: lc-17 | difficulty: Medium | related: lc-20, lc-49 -->

## Problem

On a phone keypad each digit from 2 to 9 stands for 3 or 4 letters. Given a string of up to 4 such digits, return every string of letters it can stand for, in any order. [Full problem on LeetCode](https://leetcode.com/problems/letter-combinations-of-a-phone-number/).

Example: `"38"` stands for one of `def` and then one of `tuv`. There are 9 results: `dt, du, dv, et, eu, ev, ft, fu, fv`.

Code: [letter_combinations.py](letter_combinations.py)

## Ask first

| Question | Why it matters |
|---|---|
| What should an empty string return? | An empty list, not a list with one empty string. |
| Can there be 0, 1 or other characters? | Not here. They have no letters, so a rule would be needed: skip or raise an error. |
| Is it the standard keypad? | Yes. 7 and 9 have four letters. |
| Does the order matter? | No. |
| How long can the input be? | 4 digits, so at most 4^4 = 256 results. For long inputs a full list is impossible. |

## Key idea

Each digit is an independent choice. Picture a tree: level i chooses the letter for digit i, and each path from the root to a leaf is one result. Backtracking walks this tree and keeps only the current path.

The number of results is the product of the letter counts, between 3^n and 4^n.

## Approaches

n is the number of digits.

| Approach | Function | Time | Space besides the output |
|---|---|---|---|
| Build all 26^n strings, keep the matching ones | not in the file | O(n * 26^n) | O(n) |
| Extend all prefixes by one digit at a time | `letter_combinations_iterative` | O(n * 4^n) | O(n * 4^n), the previous level |
| Backtracking | `letter_combinations` | O(n * 4^n) | O(n) |

**Why O(n * 4^n) is the best possible.** In the worst case there are 4^n results of length n, and all of them must be written.

**Where the time goes.** The tree has 1 + 4 + ... + 4^n nodes, which is less than 1.34 * 4^n. Each leaf joins n letters. So the leaves dominate.

**Why it is correct.** Each level picks one letter of the right digit, so every result is valid. Every letter is tried at every level, so none is missing. Two different paths differ in some letter, so there are no duplicates.

## Pitfalls

- Returning `[""]` for an empty input. Both functions check for it first.
- Storing `path` itself in the result. It is one list that keeps changing, and at the end every entry is the same empty list. Store `"".join(path)`.
- Forgetting `path.pop()` after the recursive call.
- Stopping at `i == len(digits) - 1`, which drops the last letter.
- Looking up `PHONE[i]` instead of `PHONE[digits[i]]`.

## Mock interview

**Interviewer:** Given a string of digits from 2 to 9, return all letter strings it could stand for on a phone keypad.

**Candidate:** So each digit gives one of its letters, and I keep the order of the digits. For "38" I pick one of `def` and one of `tuv`, which gives 9 strings. Is that right?

**Interviewer:** Yes.

**Candidate:** Is it the standard keypad, where 7 is `pqrs` and 9 is `wxyz`?

**Interviewer:** Yes.

**Candidate:** What should I return for an empty string? I would say an empty list.

**Interviewer:** That is fine.

**Candidate:** Can the input contain 0 or 1? They have no letters.

**Interviewer:** Assume the input is valid.

**Candidate:** Does the order of the results matter, and how long is the input?

**Interviewer:** Any order. At most 4 digits.

**Candidate:** Then there are at most 4^4 = 256 results. In general, the number of results is the product of the letter counts, at most 4^n. Every result has n letters, so just writing them takes O(n * 4^n) in the worst case. I cannot beat that, so I aim for it.

**Interviewer:** What is the simplest solution?

**Candidate:** Build every string of n lowercase letters and keep those that match the digits. For 4 digits that is 26^4 = 456,976 strings for at most 256 results. For 10 digits it is about 10^14, which is hopeless. The fix is to never build a wrong string: at position i, try only the letters of digit i.

**Interviewer:** How would you do that?

**Candidate:** There are two ways. I can keep a list of prefixes and extend all of them with each new digit:

```python
def letter_combinations_iterative(digits):
    if not digits:
        return []
    combos = [""]
    for digit in digits:
        combos = [prefix + ch for prefix in combos for ch in PHONE[digit]]
    return combos
```

Or I can use backtracking, which goes down one path at a time. Both take O(n * 4^n) time. The first one keeps a whole level of prefixes in memory. Backtracking needs only O(n) besides the output, and it is easy to cut branches if more rules come later. I prefer backtracking.

**Interviewer:** Code that one.

**Candidate:**

```python
def letter_combinations(digits):
    if not digits:
        return []
    result, path = [], []

    def backtrack(i):
        if i == len(digits):
            result.append("".join(path))
            return
        for ch in PHONE[digits[i]]:
            path.append(ch)
            backtrack(i + 1)
            path.pop()

    backtrack(0)
    return result
```

`PHONE` maps each digit to its letters. The three steps in the loop are choose, explore, undo.

**Interviewer:** Why do you join the path, and not append `path` itself?

**Candidate:** `path` is a single list that I keep changing. If I stored it, every entry of the result would be the same list, and it is empty at the end. `join` makes a new string at that moment.

**Interviewer:** Walk me through "38".

**Candidate:**

- `backtrack(0)`: digit 3 has `def`. Choose `d`, the path is `[d]`.
- `backtrack(1)`: digit 8 has `tuv`. Choose `t`, the path is `[d, t]`.
- `backtrack(2)`: 2 equals the length, so store "dt" and return.
- Remove `t`, choose `u`, store "du". Remove `u`, choose `v`, store "dv". Remove `v`.
- The loop over `tuv` ends. Back at level 0, remove `d` and choose `e`.
- This gives "et", "eu", "ev", and then "ft", "fu", "fv" for `f`.

That is 9 results, which matches 3 * 3.

**Interviewer:** What would you test?

**Candidate:** An empty string gives an empty list. "7" gives 4 results. "79" gives 16. "9999" gives 256, the largest case. I would also compare the results with `itertools.product`.

**Interviewer:** What is the complexity?

**Candidate:** The tree has 1 + 4 + 16 and so on up to 4^n nodes, so O(4^n) nodes. Each leaf does an O(n) join. That is O(n * 4^n) time, which matches the size of the output. The path and the call stack take O(n) space, plus the output.

**Interviewer:** Now the input can have 20 digits.

**Candidate:** That can be 4^20 results, about 10^12. No program can return that as a list. What does the caller need? If they go through the results one at a time, I turn the function into a generator, with `yield` in place of `append`. It yields each string, and memory stays O(n). If they need the count, I multiply the letter counts.

**Interviewer:** They want the k-th result in alphabetical order.

**Candidate:** I can compute it directly. The result is like a number where each position has its own base, 3 or 4. I start with the last digit and use `divmod`.

```python
def kth_combination(digits, k):
    letters = []
    for digit in reversed(digits):  # the last position changes fastest
        options = PHONE[digit]
        k, index = divmod(k, len(options))
        letters.append(options[index])
    return "".join(reversed(letters))
```

For "38" and k = 4, counted from 0: digit 8 gives `divmod(4, 3) = (1, 1)`, so `u`. Digit 3 gives `divmod(1, 3) = (0, 1)`, so `e`. The result is "eu". In the list dt, du, dv, et, eu, that is position 4. It takes O(n) time. I would also check that k is in range.

**Interviewer:** Is recursion a problem for long inputs?

**Candidate:** The depth is n, so 20 is fine. Python's default limit is 1000. For anything near that I would use a stack of prefixes, where the length of a prefix tells which digit comes next. The version that extends a list of prefixes has no recursion either.

**Interviewer:** Last one. You have a dictionary and want only the results that are real words.

**Candidate:** It depends on the use. If the word must match all digits and there are many requests, I turn it around. I translate each word to digits once, for example "cat" to "228", and store the words in a hash map under that key. A request is then one lookup.

```python
def build_word_index(words):
    digit_of = {letter: digit for digit, letters in PHONE.items()
                for letter in letters}
    index = {}
    for word in words:
        index.setdefault("".join(digit_of[ch] for ch in word), []).append(word)
    return index
```

For suggestions while someone types, I put the words in a trie. The same backtracking also carries the current trie node and follows a letter only if the node has that child. Branches without words are cut at once.

**Interviewer:** What changes in your code?

**Candidate:** `backtrack` gets the trie node as a second argument. Inside the loop I skip letters that are not children of the node. At the end I store the path only if the node marks the end of a word.
