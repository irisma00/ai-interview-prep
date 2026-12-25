# 14. Longest Common Prefix
<!-- id: lc-14 | difficulty: Easy | related: lc-28, lc-49, lc-3 -->

## Problem

Given a list of strings, return the longest string that all of them start with. Return `""` if there is none. [Full problem on LeetCode](https://leetcode.com/problems/longest-common-prefix/).

Example: `["interview", "internet", "interval"]` gives `"inter"`.

Limits: 1 to 200 strings, each with 0 to 200 lowercase letters.

## Ask first

| Question | Why it matters |
|---|---|
| Can the list be empty? | The problem says no. The code returns `""` anyway. |
| Can a string be empty? | Yes, and then the answer is `""`. |
| Lowercase only? | No case or Unicode handling needed. |
| One call, or many queries on a changing set? | Many queries need a stored prefix or a trie. |

## Key idea

The answer is a prefix of every string, so it is a prefix of the first one and no longer than the shortest one. Use the first string as a reference and compare column by column. Stop at the first difference or when a string ends.

**This is optimal in the worst case.** If all n strings are the same and have length m, every one of the n × m characters must be read, because any unread character could differ.

## Approaches

Code: [`longest_common_prefix.py`](longest_common_prefix.py). Here n is the number of strings, m the length of the shortest one, and k the length of the first one.

| Function | Idea | Time |
|---|---|---|
| `longest_common_prefix_brute` | Try prefixes of the first string, longest first | O(n × k²) |
| `longest_common_prefix_sorted` | Compare only the smallest and the largest string | O(n) string comparisons, each at most the string length |
| `longest_common_prefix` | Compare column by column | O(n × m) |

**Why the smallest and largest are enough.** Let `low` and `high` be the first and last string in dictionary order, with common prefix p. Every other string lies between them. A string between two strings that start with p must also start with p. The answer cannot be longer than p, because `low` and `high` are in the list.

Other options:

- **Shrink a running prefix** string by string. Same O(n × m) bound up to string lengths, but a mismatch in the last string is found late.
- **Binary search on the length.** If length L works, every shorter length works. This is O(n × m × log m), so it is slower here.
- **Trie.** It reads every character of every string. It pays off for many prefix queries, not for one.

## Pitfalls

- **Reading `s[i]` before checking the length.** For `["ab", "a"]` this raises `IndexError`. Test `i == len(s)` first.
- **Wrong direction in the brute force.** Counting up from 0 and returning the first match always returns `""`, because every string starts with `""`.
- **Forgetting the final return.** When the whole first string matches, as in `["a", "ab"]`, the loop ends without a difference.
- **Trie without an end mark.** For `["ab", "abc"]` a walk along single children would give `"abc"`. Stop at a node where a word ends.

## Follow-ups

- **Which pair has the longest common prefix?** Sort the strings. The best pair is adjacent in sorted order.

## Mock interview

**Interviewer:** Write a function that finds the longest common prefix of a list of strings.

**Candidate:** So for `["interview", "internet", "interval"]` I return `"inter"`, and for `["cat", "dog"]` I return the empty string?

**Interviewer:** Yes.

**Candidate:** Can the list be empty, or can a single string be empty?

**Interviewer:** There is always at least one string. A string can be empty.

**Candidate:** If any string is empty, the answer is empty. With a single string, the answer is that string. Are the characters only lowercase letters?

**Interviewer:** Yes. Up to 200 strings with up to 200 characters each.

**Candidate:** So at most 40,000 characters in total. Is this one call, or many queries on the same set?

**Interviewer:** One call for now.

**Candidate:** The answer must be a prefix of the first string. The brute force tries each prefix of the first string, from longest to shortest, and returns the first one that all strings start with. If the first string has k characters, that is k prefixes, n strings, and up to k steps per check, so O(n × k²). It would pass, but it compares the same first characters again and again.

**Interviewer:** How do you avoid that?

**Candidate:** I compare column by column. First character 0 of all strings, then character 1, and so on. I stop at the first difference, or when a string has no more characters. Each character is read at most once, so it is O(n × m), where m is the length of the shortest string.

**Interviewer:** Can it be done faster?

**Candidate:** Not in the worst case. If all strings are identical, I must read every character to be sure, because any one I skip could be different.

**Interviewer:** Did you consider other approaches?

**Candidate:** A trie works, but it reads every string completely before it can answer, so it only helps with many queries. Another idea is to look only at the smallest and the largest string in dictionary order. Everything else lies between them, so the common prefix of those two is shared by all. That is short, but it needs a proof. I prefer the column scan.

**Interviewer:** Code it.

**Candidate:**

```python
def longest_common_prefix(strs):
    if not strs:
        return ""
    first = strs[0]
    for i, ch in enumerate(first):
        for s in strs[1:]:
            if i == len(s) or s[i] != ch:
                return first[:i]
    return first
```

The first string is the reference. For each position I check all other strings. If one has ended or has a different character, the prefix is everything before position i. If the loop finishes, the whole first string is the prefix.

**Interviewer:** Why is the length check first?

**Candidate:** `or` stops at the first true condition. If `i` equals the length of `s`, Python never evaluates `s[i]`, which would raise an error.

**Interviewer:** Run your example.

**Candidate:** `["interview", "internet", "interval"]`.

| i | characters | result |
|---|---|---|
| 0 | i, i, i | match |
| 1 | n, n, n | match |
| 2 | t, t, t | match |
| 3 | e, e, e | match |
| 4 | r, r, r | match |
| 5 | v, n | different, return `first[:5]` = `"inter"` |

At position 5 I stop at the second string and never look at the third.

**Interviewer:** Edge cases?

**Candidate:** `[""]`: the outer loop does not run and I return the empty string. `["ab", "a"]`: at position 1 the second string has ended, so I return `"a"`. `["a", "ab"]`: the first string finishes and I return `"a"`. `["same", "same"]`: I return `"same"`.

**Interviewer:** Complexity?

**Candidate:** O(n × m) time in the worst case, and much less when there is an early difference. The algorithm needs only two indices. `strs[1:]` copies the list of references in each round, which does not change the time bound. I could loop over `strs` directly to avoid the copy, since comparing the first string with itself does no harm.

**Interviewer:** Now strings are added over time, and I ask for the current prefix millions of times.

**Candidate:** Adding a string can only shorten the prefix. So I store the current prefix and compare it with each new string. An insert costs at most the length of the prefix, and a query is O(1).

**Interviewer:** And if strings can also be deleted?

**Candidate:** Then the prefix can grow back, and one stored value is not enough. I would keep a trie where each node counts the strings that pass through it. The answer is the path from the root while that count equals the total number of strings. Insert and delete cost the length of the string.

**Interviewer:** What if the data does not fit on one machine?

**Candidate:** The operation is associative: the prefix of all strings equals the prefix of the partial prefixes. Each machine computes the result for its part and sends one string. A final step combines them in the same way.

**Interviewer:** Last one: Unicode input, and upper and lower case should count as equal.

**Candidate:** I would first bring all strings to one Unicode form, such as NFC, and apply `casefold`. The scan stays the same. One detail to settle: case folding can change the length, for example the German ß becomes ss. So I need to know whether to return the original text or the folded text.

**Interviewer:** Good, that is all.
