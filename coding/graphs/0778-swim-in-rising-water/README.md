# 778. Swim in Rising Water
<!-- id: lc-778 | difficulty: Hard | related: lc-1970, lc-200, lc-743, lc-410 -->

## Problem

An n by n grid holds the heights 0 to n^2 - 1, each once. At time t, every cell of height t or less is under water. You can swim between neighboring cells that are both under water, and swimming takes no time. Return the earliest time at which you can get from the top left cell to the bottom right cell. n is at most 50. [Full problem on LeetCode](https://leetcode.com/problems/swim-in-rising-water/).

Example: the answer is 4. The path 0, 1, 2, 3, 4 never goes above 4.

```
0 1 2
8 7 3
6 5 4
```

Code: [swim_in_rising_water.py](swim_in_rising_water.py)

## Ask first

| Question | Why it matters |
|---|---|
| Must the start cell be under water too? | Yes. If the start has height 5, the answer is at least 5. |
| Does moving take time? | No. Only the highest cell on the path counts, not its length. |
| Are the heights exactly 0 to n^2 - 1, each once? | Yes. That limits the answer, and one new cell floods at each time step. |
| Is there always an answer? | Yes. At time n^2 - 1 every cell is under water. |
| Are diagonal moves allowed? | No. |
| May I change the grid? | Safer not to. The code uses a separate `seen` set. |

## Key idea

The path length does not matter. The cost of a path is its highest cell. So the task is: find the path from corner to corner whose highest cell is as low as possible. This is called a minimax or bottleneck path.

Another useful fact: more water never blocks a path. If the target can be reached at time t, it can be reached at every later time.

## Approaches

| Approach | Function | Time | Space |
|---|---|---|---|
| Raise the water step by step, search each time | `swim_brute` | O(n^4) | O(n^2) |
| Binary search on the water level | `swim_binary_search` | O(n^2 log n) | O(n^2) |
| Flood cells in height order, union-find | `swim_union_find` | almost O(n^2), see below | O(n^2) |
| Dijkstra with a min-heap | `swim_in_water` | O(n^2 log n) | O(n^2) |

**Why Dijkstra works with a maximum.** Extending a path can only keep or raise its highest cell. So the values that leave the heap never go down. When the target leaves the heap, no other path can be better.

**Why a cell can be marked when it is added.** The first neighbor that leaves the heap next to a cell has the lowest value of all its neighbors. The value `max(highest, grid[r][c])` is then already the best one for that cell.

**Why a plain queue is wrong.** A queue removes cells in order of the number of moves, but moves are free here. In the example, the 8 below the start is one move away, so it is handled early. It passes the value 8 on to its neighbors, those cells are marked as seen, and the answer becomes 8 instead of 4. A visited set is only safe if cells leave the queue in order of the cost that is minimized.

**Binary search on the example.** `can_reach` gives false for 0 to 3 and true from 4 on.

| low | high | middle | reachable | next range |
|---|---|---|---|---|
| 0 | 8 | 4 | yes | 0 to 4 |
| 0 | 4 | 2 | no | 3 to 4 |
| 3 | 4 | 3 | no | 4 to 4 |

**Union-find.** Each time step floods one cell. Join it with its flooded neighbors and stop when the two corners are in one group. The heights are 0 to n^2 - 1, so no sorting is needed. The function shortens paths in `find` but does not join by size. That gives O(log n) per step on average over the whole run. Joining by size as well makes a step almost constant.

## Pitfalls

- Starting at 0 instead of `grid[0][0]`.
- Adding heights instead of taking the maximum. That solves a different problem.
- Using a queue with a visited set in a single pass.
- In union-find, joining a neighbor that is not flooded yet.
- Recursive DFS. A long winding path can have more than 1000 cells.

## Follow-ups

**The heights go up to 10^9 and can repeat.** Dijkstra does not change. Binary search runs over the sorted different heights, or over the full range in about 30 steps. Union-find must sort the cells first.

**Can the log factor go away?** Yes. The values are integers below n^2, so an array of n^2 lists can replace the heap. Go through the times in increasing order. Each cell is added and removed once, so O(n^2) in total.

## Mock interview

**Interviewer:** You have an n by n grid of heights. At time t, all cells of height at most t are under water. You can swim up, down, left and right between cells under water, in no time. When can you first get from the top left to the bottom right?

**Candidate:** Moving is free, so the length of the path does not matter. Only its highest cell does. I am looking for the path whose highest cell is as low as possible. Is that right?

**Interviewer:** Yes.

**Candidate:** Does the start cell also have to be under water? If it has height 5, is the answer at least 5?

**Interviewer:** Yes, both corners must be under water.

**Candidate:** What are the limits on n and on the heights?

**Interviewer:** n is at most 50. The heights are the numbers 0 to n^2 - 1, each used once.

**Candidate:** So at time n^2 - 1 everything is flooded, and an answer always exists. Also, exactly one cell floods at each step. May I change the grid?

**Interviewer:** Please leave it as it is.

**Candidate:** Then I start simple. More water never blocks a path, so I can test t = 0, 1, 2 and so on, and return the first time when the target can be reached. The test is a search that uses only cells of height at most t.

```python
def can_reach(grid, water):
    n = len(grid)
    if grid[0][0] > water:
        return False
    seen = {(0, 0)}
    stack = [(0, 0)]
    while stack:
        row, col = stack.pop()
        if row == col == n - 1:
            return True
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if (0 <= r < n and 0 <= c < n
                    and (r, c) not in seen and grid[r][c] <= water):
                seen.add((r, c))
                stack.append((r, c))
    return False
```

One test costs O(n^2), and there are up to n^2 times, so O(n^4). For n = 50 that is about 6 million cell visits.

**Interviewer:** How would you make it faster?

**Candidate:** The test gives false up to some time and true from then on. So I can binary search for the first true. That is about 12 tests for n = 50, and O(n^2 log n) in total.

I can also do it in one pass with Dijkstra's algorithm, where the cost of a path is its highest cell instead of a sum. I keep a min-heap of cells that I can go to next. The key is the lowest water level at which I can stand there. I always take the smallest key.

**Interviewer:** Both have the same complexity. Which one do you choose?

**Candidate:** Dijkstra. It is one pass, and it still works if the heights are huge or if moves cost time.

**Interviewer:** Go ahead.

**Candidate:**

```python
def swim_in_water(grid):
    n = len(grid)
    heap = [(grid[0][0], 0, 0)]
    seen = {(0, 0)}
    while heap:
        highest, row, col = heapq.heappop(heap)
        if row == col == n - 1:
            return highest
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if 0 <= r < n and 0 <= c < n and (r, c) not in seen:
                seen.add((r, c))
                heapq.heappush(heap, (max(highest, grid[r][c]), r, c))
```

The heap starts with `grid[0][0]`, not 0, because the start must be flooded too. For each neighbor I add the maximum of the path so far and the neighbor's height.

**Interviewer:** The textbook version marks a cell when it leaves the heap. You mark it when it is added. Is that safe?

**Candidate:** Here it is. The keys that leave the heap never go down, because the maximum can only stay or grow. So the first neighbor that reaches a cell has the lowest key of all its neighbors. The value I store is already the best one for that cell. In general Dijkstra with different edge weights this would be wrong.

**Interviewer:** Walk me through an example.

**Candidate:** I use a 3 by 3 grid with the rows `0 1 2`, `8 7 3`, `6 5 4`. Each entry is the level and the cell.

| Leaves the heap | Added |
|---|---|
| 0 at (0,0) | 8 at (1,0), 1 at (0,1) |
| 1 at (0,1) | 7 at (1,1), 2 at (0,2) |
| 2 at (0,2) | 3 at (1,2) |
| 3 at (1,2) | 4 at (2,2) |
| 4 at (2,2) | target, return 4 |

The entries 7 and 8 never leave the heap.

**Interviewer:** Why do you need a heap? A normal queue with a visited set visits each cell once and has no log factor.

**Candidate:** It would be faster, but wrong. A queue removes cells by the number of moves. In this grid the 8 is one move from the start. It would be handled second and would pass the value 8 to the 6 and the 7. They are then marked with 8, and the 8 spreads to the target. The result would be 8. The visited set fixes a cell at its first value, so the first value must be the best one. Only the heap gives that order.

**Interviewer:** Is there any way to use a queue?

**Candidate:** Two ways. I can drop the visited set and add a cell again when its value improves. That is correct, but cells are handled many times. Or I can use the queue inside the binary search, where the test is only about reaching the target, not about cost.

**Interviewer:** Edge cases?

**Candidate:** With n = 1 the start is the target, and I return its height, which is 0. If the start is the highest cell on the way, as in `3 0` and `1 2`, the first key is 3 and the answer is 3. If the target is the highest, the last maximum covers it. I also avoid recursion, because a winding path can be longer than Python's limit of 1000 calls.

**Interviewer:** Complexity?

**Candidate:** Each of the n^2 cells enters and leaves the heap at most once, at O(log n) each. So O(n^2 log n) time and O(n^2) space.

**Interviewer:** You said that exactly one cell floods per step. Can you use that?

**Candidate:** Yes, with union-find. I store the position of each height. Then I go through t = 0, 1, 2 and so on, flood that cell, and join it with its neighbors that are already flooded. The first t at which both corners are in the same group is the answer. There is no sorting. With path compression and union by size, this is almost linear in the number of cells. It is Kruskal's algorithm for a minimum spanning tree, stopped early.

**Interviewer:** What if I want the path itself?

**Candidate:** When I add a cell to the heap, I store the cell I came from. From the target I follow these links back and reverse them.

**Interviewer:** What if each move takes one unit of time, and you may wait in place?

**Candidate:** Then I arrive at a neighbor at `max(t + 1, height)`. Arrival times still only grow along a path, so the same algorithm works with that key.

**Interviewer:** And many questions with different start and target cells on the same grid?

**Candidate:** I would build the minimum spanning tree once, with each edge costing the higher of its two cells. The best path between two cells runs along that tree. The answer is the largest edge on the tree path, and binary lifting finds it in O(log n) per question.
