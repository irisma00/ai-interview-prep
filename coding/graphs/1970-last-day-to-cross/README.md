# 1970. Last Day Where You Can Still Cross
<!-- id: lc-1970 | difficulty: Hard | related: lc-778, lc-200, lc-410 -->

## Problem

A grid starts as all land on day 0. Each day one given cell floods and stays flooded, until the whole grid is water. Find the last day on which you can still walk from the top row to the bottom row over land, moving up, down, left or right. The grid has at least 2 rows, 2 columns and at most 20,000 cells. [Full problem on LeetCode](https://leetcode.com/problems/last-day-where-you-can-still-cross/).

Example: a 3 by 3 grid. The number in a cell is the day it floods.

```
2 7 4
5 1 8
6 9 3
```

After day 2, the right column is still dry. On day 3 the bottom right cell floods, and the way is blocked. The answer is 2.

Code: [last_day_to_cross.py](last_day_to_cross.py)

## Ask first

| Question | Why it matters |
|---|---|
| Can a flooded cell dry again? | No. So once the way is blocked, it stays blocked. Everything below depends on this. |
| Do the coordinates start at 1? | Yes. Convert them once. |
| Does each cell appear exactly once? | Yes. After the last day everything is water. |
| May I start at any top cell and end at any bottom cell? | Yes. The search starts from the whole top row. |
| Are diagonal steps allowed? | No. |
| How large is the grid? | N = rows * cols is at most 20,000. N^2 is 400 million, too slow in Python. The grid can also be 2 by 10,000. |
| Are all days known in advance? | Yes. That allows going backward in time. |

## Key idea

**One switch.** Land only shrinks. A path that exists on some day also existed on every earlier day. So "can cross" is true up to the answer and false after it. Binary search finds the switch.

**Flood day.** Store the day on which each cell floods. On day d, a cell is dry exactly when its flood day is greater than d. A test of any day is then one search, with no need to replay the floods.

**Backward in time.** Union-find can join groups but cannot split them. Going forward, land disappears. Going backward, land appears, and groups only join.

## Approaches

N is the number of cells.

| Approach | Function | Time | Space |
|---|---|---|---|
| Test day after day | `latest_day_brute` | O(N^2) | O(N) |
| Binary search on the day, BFS as the test | `latest_day_binary_search` | O(N log N) | O(N) |
| Backward in time with union-find | `latest_day_to_cross` | almost O(N), see below | O(N) |

**Union-find details.** Two extra nodes stand for the top edge and the bottom edge. Cells in the first row join `top`, cells in the last row join `bottom`. One comparison of `find(top)` and `find(bottom)` then answers "is any top cell connected to any bottom cell". The function shortens paths in `find` but does not join by size, which gives O(log N) per step on average over the whole run. Joining by size as well makes a step almost constant.

**Why the first hit going backward is the last day.** The days are tested in the order N - 1, N - 2, and so on. The first one that works is the largest one that works.

**A second view: a wall of water.** Crossing is impossible exactly when flooded cells form a chain from the left edge to the right edge, where cells that touch at a corner count as connected. A walker without diagonal moves cannot pass between two such cells. In the example, the cells flooded on days 1, 2 and 3 form the diagonal, and that is the wall. So union-find can also run forward on water, with a left node and a right node and 8 directions.

**Limits for the answer.** `cols - 1 <= answer <= N - rows`. A wall needs at least one flooded cell in each column. A path needs at least one dry cell in each row.

## Pitfalls

- **An endless binary search.** `low = middle` needs a middle that is rounded up. `high = middle` needs one that is rounded down. With two values left, check that both branches shrink the range.
- Starting BFS from one top cell only.
- Forgetting that the input counts from 1.
- Being off by one with days. After `cells[day]` is dried in the backward loop, the dry cells are `cells[day:]`, which is the state after `day` floods. So `day` is returned.
- Computing the cell number as `r * rows + c`. It must be `r * cols + c`.
- In the backward version, joining a neighbor that is not dry yet.
- Using 4 directions for the wall of water. It misses diagonal walls.

## Follow-ups

**Many questions "can I cross on day d".** Compute the answer once. Then each question is `d <= answer`.

**Return the path.** Run BFS for the answer day, store where each cell was reached from, and walk back.

**Another way to solve it?** The answer is the best path's smallest flood day, minus 1. Dijkstra with a max-heap finds the path whose smallest value is as large as possible. It is the mirror image of [778. Swim in Rising Water](../0778-swim-in-rising-water/README.md).

## Mock interview

**Interviewer:** A grid is all land on day 0. You get a list of cells, and on each day the next cell in the list floods. Find the last day on which you can still walk from the top row to the bottom row.

**Candidate:** Let me restate it. After the first d cells have flooded, I look for a path over land from any cell in the top row to any cell in the bottom row. I want the largest d for which it exists. I move in four directions only?

**Interviewer:** Yes.

**Candidate:** Do the coordinates start at 1, and does the list contain every cell exactly once?

**Interviewer:** Yes to both.

**Candidate:** Can a flooded cell become land again?

**Interviewer:** No. Why do you ask?

**Candidate:** Because then land only shrinks. A path on day d also existed on all earlier days. Once I cannot cross, I can never cross again. I want to use that.

**Interviewer:** Good. What else?

**Candidate:** The size. How many cells are there?

**Interviewer:** At most 20,000 in total. There are at least two rows and two columns.

**Candidate:** So it can be a long strip, 2 by 10,000. I will not assume a square. With N cells, N^2 is 400 million, which is too slow in Python. I aim for O(N log N) or better.

Let me take a small example. In a 3 by 3 grid I write the flood day into each cell: `2 7 4`, `5 1 8`, `6 9 3`. After day 2, the right column has the days 4, 8 and 3, so it is still dry and I can cross. On day 3 its bottom cell floods. From the top row I can still reach (2,3) in the right column, but its neighbors (2,2) and (3,3) are water. So the answer is 2.

**Interviewer:** Correct. How would you solve it?

**Candidate:** The simple way: for each day, run a BFS from all dry cells of the top row and see whether it reaches the bottom row. Stop at the first day that fails. One BFS is O(N), so all days cost O(N^2).

**Interviewer:** Which is too slow.

**Candidate:** Yes. But "can cross" is true up to some day and false after it, so I can binary search for the last true day. That is about 15 BFS runs for 20,000 cells, O(N log N).

**Interviewer:** How do you test a day without flooding the grid again?

**Candidate:** I store the flood day of each cell once. On day d, a cell is dry if its flood day is greater than d. The BFS only compares numbers.

**Interviewer:** Write it.

**Candidate:** First the table of flood days, then the test for one day, then the binary search.

```python
def _flood_days(rows, cols, cells):
    flood_day = [[0] * cols for _ in range(rows)]
    for day, (r, c) in enumerate(cells, start=1):
        flood_day[r - 1][c - 1] = day  # the input counts from 1
    return flood_day
```

```python
def _can_cross(flood_day, day):
    rows, cols = len(flood_day), len(flood_day[0])
    queue = deque((0, c) for c in range(cols) if flood_day[0][c] > day)
    seen = set(queue)
    while queue:
        row, col = queue.popleft()
        if row == rows - 1:
            return True
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if (0 <= r < rows and 0 <= c < cols
                    and (r, c) not in seen and flood_day[r][c] > day):
                seen.add((r, c))
                queue.append((r, c))
    return False
```

```python
def latest_day_binary_search(rows, cols, cells):
    flood_day = _flood_days(rows, cols, cells)
    low, high = 0, rows * cols
    while low < high:
        # round up when looking for the last True
        middle = (low + high + 1) // 2
        if _can_cross(flood_day, middle):
            low = middle
        else:
            high = middle - 1
    return low
```

`DIRECTIONS` holds the four steps. BFS starts from the whole top row at once. I use a queue and not recursion, because a path can have thousands of cells.

**Interviewer:** Why do you add 1 when you compute the middle?

**Candidate:** Because a success sets `low = middle`. If `low` and `high` are neighbors and I round down, the middle is `low`, and nothing changes. The loop never ends. Rounding up makes the middle `high`, so both branches shrink the range.

**Interviewer:** Could you write `high = middle` instead of `high = middle - 1`?

**Candidate:** Not with this rounding. With `low = 2` and `high = 3`, the middle is 3. If day 3 fails, `high` stays 3 forever. If I prefer `high = middle`, I search for the first day that fails: round down, use `low = middle + 1` on success, and return `low - 1`.

**Interviewer:** Trace your example.

**Candidate:**

| low | high | middle | dry cells have a flood day above | can cross | next range |
|---|---|---|---|---|---|
| 0 | 9 | 5 | 5 | no | 0 to 4 |
| 0 | 4 | 2 | 2 | yes, through the right column | 2 to 4 |
| 2 | 4 | 3 | 3 | no | 2 to 2 |

It returns 2.

**Interviewer:** Edge cases?

**Candidate:** Long strips in both directions, for speed. A 2 by 2 grid where (1,1) and (2,2) flood first: the two dry cells touch only at a corner, so I cannot cross after day 2, and the answer is 1. The answer is never 0 here, because the water has to block every column, and there are at least two columns.

**Interviewer:** Can you beat O(N log N)?

**Candidate:** Almost linear, with union-find. The problem is that union-find can join groups but not split them, and each day removes land. So I go backward. I start with all water and dry the cells from the last one to the first. Now land only grows.

I add two extra nodes, one for the top edge and one for the bottom edge. A dry cell in the first row joins the top node, one in the last row joins the bottom node, and each cell joins its dry neighbors. When both extra nodes are in the same group, there is a path.

**Interviewer:** Why does that give the last day and not just some day?

**Candidate:** I test the days from the largest to the smallest. The first one that works is the largest.

**Interviewer:** Code it.

**Candidate:**

```python
def latest_day_to_cross(rows, cols, cells):
    top, bottom = rows * cols, rows * cols + 1
    parent = list(range(rows * cols + 2))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    dry = [[False] * cols for _ in range(rows)]
    for day in range(len(cells) - 1, -1, -1):
        row, col = cells[day][0] - 1, cells[day][1] - 1
        dry[row][col] = True
        here = row * cols + col
        if row == 0:
            parent[find(here)] = find(top)
        if row == rows - 1:
            parent[find(here)] = find(bottom)
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if 0 <= r < rows and 0 <= c < cols and dry[r][c]:
                parent[find(here)] = find(r * cols + c)
        if find(top) == find(bottom):
            # cells[day] floods on day + 1, so day is the last good one
            return day
    return 0
```

`cells[day]` floods on day `day + 1`. After I dry it, the grid is in the state after `day` floods, so I return `day`.

**Interviewer:** Run it on the example.

**Candidate:** The cells in order of flooding are (2,2), (1,1), (3,3), (1,3), (2,1), (3,1), (1,2), (2,3), (3,2). I go backward.

| `day` | Cell dried | What it joins |
|---|---|---|
| 8 | (3,2) | bottom |
| 7 | (2,3) | nothing yet |
| 6 | (1,2) | top |
| 5 | (3,1) | bottom, and (3,2) |
| 4 | (2,1) | (3,1) |
| 3 | (1,3) | top, (1,2) and (2,3) |
| 2 | (3,3) | bottom, (2,3) and (3,2) |

After day 2, the top group contains (2,3), which joins (3,3) and the bottom. So it returns 2.

**Interviewer:** Complexity?

**Candidate:** Each cell is dried once, with a handful of joins. This version shortens paths in `find` but does not join by size, so it is O(N log N) as a guaranteed bound and close to linear in practice. If I also attach the smaller group to the larger one, each step is amortized O(alpha(N)), which is at most 4 for any real input. Space is O(N).

**Interviewer:** Is there a way without going backward?

**Candidate:** Yes. I can look at what blocks the way. I cannot cross exactly when the water forms a wall from the left edge to the right edge. Two water cells that touch at a corner count as connected, because the walker cannot slip between them. So I run union-find forward on the water cells, with 8 directions and two extra nodes for the left and right edge. When they connect on day d, the answer is d - 1. In the example, days 1, 2 and 3 flood the diagonal. On day 3 the wall is complete, so the answer is 2.

```python
def latest_day_water_wall(rows, cols, cells):
    left, right = "left", "right"
    parent = {left: left, right: right}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for day, (r, c) in enumerate(cells, start=1):
        parent[r, c] = (r, c)
        if c == 1:
            parent[find((r, c))] = find(left)
        if c == cols:
            parent[find((r, c))] = find(right)
        for other in ((r + dr, c + dc)
                      for dr in (-1, 0, 1) for dc in (-1, 0, 1)):
            if other in parent:
                parent[find((r, c))] = find(other)
        if find(left) == find(right):
            return day - 1
```

**Interviewer:** When is that better?

**Candidate:** When the cells arrive one at a time. It works in the given order and stops when the wall closes. It also stores only flooded cells, which helps on a huge grid with little water.

**Interviewer:** What if cells can dry again?

**Candidate:** Then there is no single last day in that sense, and binary search does not work. If I know all events in advance, I put the time span in which each cell is dry into a segment tree over time. I walk the tree with a union-find that can undo joins. This is called offline dynamic connectivity, and it takes about O(N log^2 N). If the events are live, it is much harder. I would first ask whether a new BFS per question is fast enough.

**Interviewer:** And if the walker can move diagonally?

**Candidate:** Then land connects in 8 directions, and the wall of water has to connect in 4. Only the lists of neighbors change.
