# 11. Container With Most Water
<!-- id: lc-11 | difficulty: Medium | related: lc-15, lc-1, lc-121 -->

## Problem

Each number in a list is the height of a vertical line at that position. Choose two lines. The water between them has the width of their distance and the height of the shorter line. Return the largest area. [Full problem on LeetCode](https://leetcode.com/problems/container-with-most-water/).

Example: `[3, 9, 4, 7, 2, 8, 5]` gives 32. The lines with heights 9 (position 1) and 8 (position 5) are 4 apart, so the area is 4 × 8.

Limits: 2 to 10⁵ lines, heights from 0 to 10⁴.

## Ask first

| Question | Why it matters |
|---|---|
| Do the lines in between block the water? | No. If they did, it would be a different problem (trapping rain water). |
| Is the width the difference of the positions? | Yes, `right - left`, without + 1. |
| Can a height be 0? | Yes, the area is then 0. |
| Return the area or the two positions? | The area. |

With 10⁵ lines there are about 5 × 10⁹ pairs, so a check of all pairs is too slow. The largest possible area is below 10⁹ and fits in 32 bits.

## Key idea

Start with the widest container and move the **shorter** line inward.

This is safe. Say the left line is the shorter one. Every other container that uses it is narrower, and its height is still at most the left line. So none of them can be better than the current one, and the left line can be dropped.

Moving the taller line cannot help: the width shrinks, and the short line still limits the height.

## Approaches

Code: [`container_with_most_water.py`](container_with_most_water.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `max_area_brute` | Try every pair | O(n²) | O(1) |
| `max_area` | Two pointers, always move the shorter line | O(n) | O(1) |

A solution in between: go through the lines from tallest to shortest and remember the smallest and largest position so far. Each new line is the shorter side, so its best partner is the farthest position. This costs O(n log n) time and O(n) space.

**Proof that the best pair is never skipped.** Let (i, j) be a best pair. Look at the first moment when a pointer is about to leave i or j. Say it is the left pointer at i, while the right pointer is at some r ≥ j. The left pointer moves only if its line is the shorter one. So the current area is (r - i) × height[i]. This is at least (j - i) × min(height[i], height[j]), which is the best area, and it has just been recorded. The other side is symmetric.

## Pitfalls

- **Moving the taller line.** The area can never grow that way, and the best pair can be lost.
- **Using the taller height.** Water runs over the shorter line, so take `min`.
- **Using `right - left + 1`.** The lines are positions, not cells.
- **Mixing it up with trapping rain water.** There, the bars in between matter.

## Follow-ups

- **How do you return the positions too?** Store `left` and `right` whenever the best area improves.

## Mock interview

**Interviewer:** You get a list of heights. Each one is a vertical line at its position. Choose two lines so that the container between them holds the most water, and return that amount.

**Candidate:** The amount is the distance between the two lines times the height of the shorter one. For `[3, 9, 4, 7, 2, 8, 5]`, lines 9 and 8 are 4 apart, so they hold 4 times 8, which is 32. Is that how you mean it?

**Interviewer:** Yes.

**Candidate:** Do the lines between the two block the water?

**Interviewer:** No, ignore them.

**Candidate:** Can heights be zero, and are there always at least two lines?

**Interviewer:** Heights go from 0 to 10,000. There are between 2 and 100,000 lines.

**Candidate:** Do you want only the area, not the positions?

**Interviewer:** Only the area.

**Candidate:** The area is at most about 10⁴ times 10⁵, so 10⁹, which fits in a 32-bit integer.

The brute force checks every pair. That is O(n²) time and O(1) space. With 100,000 lines there are about five billion pairs, so it is too slow.

**Interviewer:** What can you do better?

**Candidate:** The shorter line limits the height. I start with the widest container, the first and the last line. Say the left one is shorter. Any other container with that left line is narrower, and it cannot be higher than the left line. So it cannot beat what I just measured. I can drop the left line and move the left pointer inward. If the right one is shorter, I move the right pointer. Each step removes one line, so it is O(n) time and O(1) space.

**Interviewer:** Why not move the taller line?

**Candidate:** The width gets smaller, and the height is still limited by the short line. So the area cannot grow. The only chance for a larger area is to replace the shorter line.

**Interviewer:** What if both are equal?

**Candidate:** Then the argument works for both lines, so I may move either one. I will move the right one.

**Interviewer:** Code it.

**Candidate:**

```python
def max_area(height):
    left, right = 0, len(height) - 1
    best = 0
    while left < right:
        best = max(best, (right - left) * min(height[left], height[right]))
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return best
```

**Interviewer:** Trace your example.

**Candidate:** `[3, 9, 4, 7, 2, 8, 5]`.

| left (height) | right (height) | area | best | move |
|---|---|---|---|---|
| 0 (3) | 6 (5) | 6 × 3 = 18 | 18 | left |
| 1 (9) | 6 (5) | 5 × 5 = 25 | 25 | right |
| 1 (9) | 5 (8) | 4 × 8 = 32 | 32 | right |
| 1 (9) | 4 (2) | 3 × 2 = 6 | 32 | right |
| 1 (9) | 3 (7) | 2 × 7 = 14 | 32 | right |
| 1 (9) | 2 (4) | 1 × 4 = 4 | 32 | right, pointers meet |

The answer is 32, after 6 steps. There are 21 pairs.

**Interviewer:** What would you test?

**Candidate:** Two lines, the smallest input. A line of height 0, like `[0, 5]`, which gives 0. Equal heights, `[4, 4, 4, 4]`, which gives 3 × 4 = 12. Rising and falling heights, where one pointer does all the moves. And I would compare with the brute force on random small lists.

**Interviewer:** Complexity?

**Candidate:** Each step moves one pointer, so there are n - 1 steps. O(n) time, O(1) space.

**Interviewer:** Can you give a more formal proof?

**Candidate:** Take a best pair (i, j). At the start the pointers are at or outside of it. Look at the first moment when a pointer is about to leave i or j. Say the left pointer is at i, and the right pointer is at some r that is j or larger. The left pointer only moves if its line is not taller than the right one. So the current area is r minus i, times the height of i. The width is at least j minus i, and the height of i is at least the minimum of the two heights in the best pair. So the current area is at least the best area, and I have recorded it. The other side works the same way.

**Interviewer:** Could you skip more lines?

**Candidate:** Yes. If I just measured a container with water height h, every inner line with height at most h can be skipped, because the width only shrinks.

```python
def max_area_skip(height):
    left, right = 0, len(height) - 1
    best = 0
    while left < right:
        level = min(height[left], height[right])
        best = max(best, (right - left) * level)
        while left < right and height[left] <= level:
            left += 1
        while left < right and height[right] <= level:
            right -= 1
    return best
```

It is still O(n), but it computes fewer areas.

**Interviewer:** What if the lines in between did block the water?

**Candidate:** Then it is the trapping rain water problem. The water above a position is the smaller one of the highest bar to its left and the highest bar to its right, minus the height at that position. I can compute this with two pointers and two running maxima, always moving the side with the smaller maximum. That is also O(n) time and O(1) space.

**Interviewer:** Great, that is all.
