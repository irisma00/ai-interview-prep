# 128. Longest Consecutive Sequence
<!-- id: lc-128 | difficulty: Medium | related: lc-217, lc-268, lc-1, lc-200 -->

## Problem

Given an unsorted list of integers, return the length of the longest run of values x, x + 1, x + 2, ... that all appear in the list. Their positions do not matter. The solution should run in O(n). [Full problem on LeetCode](https://leetcode.com/problems/longest-consecutive-sequence/).

Example: `[10, 5, 12, 3, 55, 30, 4, 11, 2]` gives 4, for the run 2, 3, 4, 5.

Limits: 0 to 10⁵ numbers, values between -10⁹ and 10⁹.

## Ask first

| Question | Why it matters |
|---|---|
| Do positions matter? | No. This is about values, not about a subarray. |
| Do duplicates count twice? | No. `[1, 2, 2, 3]` gives 3. |
| Can the list be empty? | Yes, return 0. |
| Is O(n) extra space fine? | Needed for the hash set. |
| Length only, or the run itself? | Length. For the run, also store its start. |

The value range covers two billion numbers, so an array indexed by value is too large. That points to a hash set.

## Key idea

Put all values in a set. A value x is the **start of a run** exactly when x - 1 is not in the set. Count upwards only from starts.

**Why the nested loop is O(n).** Split the distinct values into maximal runs. The inner loop runs only for the first value of a run, and it walks through that run once. Each value belongs to one run, so all inner loops together take at most n steps. The outer loop adds one lookup per value.

## Approaches

Code: [`longest_consecutive_sequence.py`](longest_consecutive_sequence.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `longest_consecutive_brute` | Extend from every number, search the list each time | O(n³) | O(1) |
| `longest_consecutive_sort` | Sort, then scan neighbors | O(n log n) | O(n) |
| `longest_consecutive` | Hash set, count only from starts | O(n) average | O(n) |

Other O(n) options:

- **Expand and delete.** Take any value out of the set, remove its neighbors in both directions, and measure the run. Each value is removed once.
- **Union-find.** Values are nodes, and x is linked to x + 1. The answer is the largest component. It is more code, but it shows the graph view.
- **Radix sort plus scan.** The values fit in 32 bits, so a fixed number of passes is enough. This gives O(n) in the worst case and needs no hashing.

## Pitfalls

- **Looping over the list instead of the set.** With 50,000 copies of 1 followed by 2 to 50,000, every copy of 1 walks the whole run. That is about 2.5 × 10⁹ steps.
- **Leaving out the start check.** Then every value walks the rest of its run, which is O(n²).
- **Resetting on duplicates in the sorted version.** Equal neighbors must be skipped, otherwise `[1, 2, 2, 3]` gives 2.
- **Starting with `best = 1`.** That is wrong for the empty list.

## Mock interview

**Interviewer:** Given an unsorted list of integers, return the length of the longest consecutive sequence. The algorithm should run in O(n) time.

**Candidate:** Let me restate it. I look for values x, x + 1, x + 2 and so on that are all in the list, and I return how many there are. In `[10, 5, 12, 3, 55, 30, 4, 11, 2]` the values 2, 3, 4, 5 are there, so the answer is 4. The positions do not matter?

**Interviewer:** Right, only the values.

**Candidate:** Can the list be empty?

**Interviewer:** Yes.

**Candidate:** Then I return 0. Do duplicates count twice?

**Interviewer:** What do you think?

**Candidate:** A run consists of different values, so a duplicate should not extend it. `[1, 2, 2, 3]` should give 3.

**Interviewer:** Correct.

**Candidate:** What are the limits, and may I use extra memory?

**Interviewer:** Up to 10⁵ numbers between minus one billion and one billion. Extra memory is fine. Do not change the input.

**Candidate:** With 10⁵ numbers, a quadratic solution takes about 10¹⁰ steps, which is too slow. The value range is about two billion, so I cannot mark values in an array.

I start with a brute force. For each number x, I check whether x + 1 is in the list, then x + 2, and count. Each check scans the list, a run can have n values, and there are n starting points, so it is O(n³).

**Interviewer:** How would you improve it?

**Candidate:** One way is sorting. Then consecutive values are neighbors, and one scan finds the longest run. If the next value is one larger, the run grows. If it is equal, I skip it. Otherwise the run starts again. That is O(n log n).

**Interviewer:** We want O(n).

**Candidate:** Then I use a hash set, so a lookup is O(1) on average. But extending from every number is still quadratic. For 1 to n, I walk n steps from 1, n - 1 steps from 2, and so on.

Only the walk from the first value of a run matters. And I can recognize that value: x starts a run exactly when x - 1 is not in the set. So I skip every other value.

**Interviewer:** You still have a loop inside a loop. Why is that O(n)?

**Candidate:** The inner loop runs only from the start of a run, and it goes through that run once. Each value is in exactly one run. So over the whole algorithm the inner loop takes at most n steps. The outer loop does one lookup per value. Together that is O(n).

**Interviewer:** Go ahead and code it.

**Candidate:** First I build the set. Then I need to be careful which collection I loop over. If I loop over the list and it holds many copies of a start value, each copy walks the whole run, and it is quadratic again. So I loop over the set.

```python
def longest_consecutive(nums):
    values = set(nums)
    best = 0
    for num in values:
        if num - 1 in values:  # not the start of a run
            continue
        end = num
        while end + 1 in values:
            end += 1
        best = max(best, end - num + 1)
    return best
```

**Interviewer:** Walk through your example.

**Candidate:** `[10, 5, 12, 3, 55, 30, 4, 11, 2]`. A set has no fixed order, but the result does not depend on it. I use the input order.

| num | num - 1 in the set? | run | best |
|---|---|---|---|
| 10 | 9: no | 10, 11, 12: length 3 | 3 |
| 5 | 4: yes | skip | 3 |
| 12 | 11: yes | skip | 3 |
| 3 | 2: yes | skip | 3 |
| 55 | 54: no | 55: length 1 | 3 |
| 30 | 29: no | 30: length 1 | 3 |
| 4 | 3: yes | skip | 3 |
| 11 | 10: yes | skip | 3 |
| 2 | 1: no | 2, 3, 4, 5: length 4 | 4 |

**Interviewer:** Edge cases?

**Candidate:** The empty list: the loop does not run and I return 0. `[7]` gives 1. `[1, 2, 2, 3]` gives 3, because the set removes the duplicate. `[-1, 0, 1]` gives 3, so negative values work.

**Interviewer:** Complexity?

**Candidate:** O(n) average time and O(n) space for the set.

**Interviewer:** Why "average"?

**Candidate:** Set lookups are O(1) on average. If many values collide, a lookup can take O(n), and the total could become quadratic. If I need a guarantee, I can sort in O(n log n). Radix sort would even give O(n), because the values are bounded integers.

**Interviewer:** I want the sequence itself, not only the length.

**Candidate:** I store the start together with the best length and build the range at the end: `range(start, start + best)`. The complexity stays the same. If two runs tie, I return either one, unless you prefer a rule.

**Interviewer:** What if there is no room for a set, but you may change the input?

**Candidate:** I sort in place and scan. For strict O(1) extra space I would use heapsort, because Python's built-in sort can need O(n) extra memory. The time becomes O(n log n).

**Interviewer:** Now the numbers arrive one at a time, and after each one I want the current answer.

**Candidate:** A new value x can only join the run that ends at x - 1 and the run that starts at x + 1. So I store the length of each run at its two ends.

```python
class LongestRun:
    def __init__(self):
        self.length = {}  # correct at both ends of every run
        self.best = 0

    def add(self, x):
        if x not in self.length:
            left = self.length.get(x - 1, 0)
            right = self.length.get(x + 1, 0)
            total = left + right + 1
            self.length[x] = total
            self.length[x - left] = total
            self.length[x + right] = total
            self.best = max(self.best, total)
        return self.best
```

If I add 3, then 1, then 2: 3 and 1 are runs of length 1. Then 2 finds length 1 on both sides, so the total is 3, and I write 3 at the ends 1 and 3. Each insert is O(1) on average.

**Interviewer:** Values inside a run keep old lengths. Is that a problem?

**Candidate:** No. I only read x - 1 and x + 1 for a new x. If x - 1 were inside a run and not at its right end, then x would already be in that run and not new. The same holds for x + 1. So I only read ends, and those are correct.

**Interviewer:** Last question. Billions of numbers on many machines.

**Candidate:** I would partition by value range, because x and x + 1 must be close to each other. Hashing would scatter them. Each machine reports its longest inner run, the run that touches its lower border, the run that touches its upper border, and whether its range is completely full. One coordinator goes through the ranges in order and joins the border runs.

**Interviewer:** Very good.
