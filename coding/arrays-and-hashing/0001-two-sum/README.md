# 1. Two Sum
<!-- id: lc-1 | difficulty: Easy | related: lc-15, lc-217, lc-560 -->

## Problem

Given a list of integers and a target, return the positions of the two different elements whose sum is the target. The input has exactly one such pair. [Full problem on LeetCode](https://leetcode.com/problems/two-sum/).

Example: `nums = [8, 1, 5, 11]`, `target = 16` gives `[2, 3]`, because 5 + 11 = 16.

Limits: up to 10⁴ numbers, values and target between -10⁹ and 10⁹.

## Ask first

| Question | Why it matters |
|---|---|
| Is the list sorted? | Sorted input allows two pointers with O(1) extra space. Here it is not sorted. |
| Can values repeat? | Yes. Two equal values may be the answer, for example `[5, 5]` with target 10. |
| Can one element be used twice? | No. This decides the order of "check" and "store" in the loop. |
| Return positions or values? | Positions. Sorting the plain list would lose them. |
| What if there is no pair? | The problem promises one. The code still returns `[]`. |

## Key idea

For each number `num`, the only useful partner is `target - num`. A hash map from value to position answers "have I already seen it, and where?" in O(1) on average.

It is enough to look backwards. For the answer pair `(i, j)` with `i < j`, the element at `i` is already in the map when the loop reaches `j`.

## Approaches

Code: [`two_sum.py`](two_sum.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `two_sum_brute` | Try every pair | O(n²) | O(1) |
| `two_sum_sorted` | Sort (index, value) pairs, move two pointers inward | O(n log n) | O(n) |
| `two_sum` | One pass with a hash map | O(n) average | O(n) |

With n = 10⁴ there are about 5 × 10⁷ pairs. Brute force is slow in Python but not impossible. The hash map is the expected answer.

Why the two pointers in `two_sum_sorted` are safe: if the smallest and largest remaining values add up to too little, the smallest one cannot reach the target with any remaining partner, so it can be dropped. The other side is symmetric.

## Pitfalls

- **Storing before checking.** With target 16, the number 8 would find itself and return the same position twice. `two_sum` checks first and stores after.
- **Sorting the plain list.** The original positions are lost. Sort pairs instead, as `two_sum_sorted` does.
- **Using `target - num in nums` on the list.** That is a linear scan inside a loop, so the total is O(n²).
- **Building the whole map first and forgetting to compare positions.** A two-pass version must check that the partner is a different element.

## Follow-ups

- **What if the numbers arrive as a stream?** The one-pass version already works. It needs memory for every distinct value seen so far.
- **What about three numbers?** Sort, fix one number, and run two pointers on the rest: O(n²).

## Mock interview

**Interviewer:** You get a list of integers and a target. Return the positions of the two elements that add up to the target.

**Candidate:** Let me check that I understand. For `[8, 1, 5, 11]` and target 16, I return `[2, 3]`, because 5 plus 11 is 16. I return positions, not values.

**Interviewer:** Correct.

**Candidate:** Can the list contain duplicates?

**Interviewer:** Yes.

**Candidate:** So `[5, 5]` with target 10 gives `[0, 1]`. But I may not use one element twice, so in my first example 8 cannot pair with itself?

**Interviewer:** Right.

**Candidate:** Is the list sorted?

**Interviewer:** No.

**Candidate:** Does the order of the two positions matter, and is there always an answer?

**Interviewer:** Any order. There is always exactly one answer.

**Candidate:** How large are the list and the values?

**Interviewer:** Up to ten thousand numbers. Values can be large and negative.

**Candidate:** Then I cannot use the values as array positions. The simplest solution is to try every pair with two loops. That is O(n²) time and O(1) space. For ten thousand numbers it is about fifty million pairs, which is slow in Python.

**Interviewer:** Can you do better?

**Candidate:** For each number I know exactly which partner I need: the target minus that number. The inner loop only searches for that partner. If I keep a hash map from value to position, the search is O(1) on average, and the whole thing is O(n) time and O(n) space.

**Interviewer:** Would sorting help?

**Candidate:** It would work with two pointers, but I would have to sort pairs of index and value to keep the positions. That is O(n log n) time and still O(n) space, so the hash map is better here.

**Interviewer:** Go ahead and code the hash map.

**Candidate:**

```python
def two_sum(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        if target - num in seen:
            return [seen[target - num], i]
        # store after the check, so an element never pairs with itself
        seen[num] = i
    return []
```

I check for the partner first and store the current number after. The final `return []` is only reached if there is no pair.

**Interviewer:** Is it a problem that you only look at earlier elements?

**Candidate:** No. For the answer pair, one position comes first. When I reach the second one, the first is already in the map. So one pass is enough.

**Interviewer:** Run it on your example.

**Candidate:** `nums = [8, 1, 5, 11]`, target 16.

| i | num | needed | in the map? | map after |
|---|---|---|---|---|
| 0 | 8 | 8 | no, the map is empty | {8: 0} |
| 1 | 1 | 15 | no | {8: 0, 1: 1} |
| 2 | 5 | 11 | no | {8: 0, 1: 1, 5: 2} |
| 3 | 11 | 5 | yes, at position 2 | return `[2, 3]` |

The first row shows why the order matters. If I stored 8 before checking, it would match itself.

**Interviewer:** What happens with `[5, 5]` and target 10?

**Candidate:** The first 5 needs 5, the map is empty, so I store position 0. The second 5 needs 5 and finds position 0. I return `[0, 1]`. With negative numbers, `[-3, 8, 3, 1]` and target 0 gives `[0, 2]`.

**Interviewer:** What is the complexity?

**Candidate:** O(n) time on average, because each number does one lookup and one insert. The space is O(n) for the map. Hash lookups can degrade with many collisions, so the O(n) is an average, not a worst case.

**Interviewer:** What if the list were sorted?

**Candidate:** I would put one pointer at each end. If the sum is too small, I move the left pointer right. If it is too large, I move the right pointer left. That is O(n) time and O(1) extra space.

**Interviewer:** Why does that never skip the answer?

**Candidate:** Say the sum is too small. The right value is the largest one left, so the left value cannot reach the target with any remaining partner. Dropping it is safe. The same argument works on the other side.

**Interviewer:** Now I have one fixed list and many targets.

**Candidate:** I would sort once with the positions attached and run two pointers for each target, which is O(n) per query with no new memory. If the list is small and there are very many queries, I could store every pair sum once. That costs O(n²) time and space, and then each query is one lookup.

**Interviewer:** And if I want every pair, not just one?

**Candidate:** I would map each value to a list of its positions and output all earlier partners for each number. The time is O(n) plus the size of the output, and the output can be quadratic when many values are equal.

**Interviewer:** Good. That covers it.
