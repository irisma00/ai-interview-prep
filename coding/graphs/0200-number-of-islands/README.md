# 200. Number of Islands
<!-- id: lc-200 | difficulty: Medium | related: lc-207, lc-778, lc-1970 -->

## Problem

A grid holds `"1"` for land and `"0"` for water. Count the groups of land cells that are connected up, down, left or right. The grid is at most 300 by 300. [Full problem on LeetCode](https://leetcode.com/problems/number-of-islands/).

Example: this grid has 2 islands. The bottom right cell touches the other island only at a corner.

```
1 1 0
0 1 0
0 0 1
```

Code: [number_of_islands.py](number_of_islands.py)

## Ask first

| Question | Why it matters |
|---|---|
| Are the cells strings or integers? | `"1" == 1` is `False` in Python, and the count would silently be 0. |
| Do diagonal cells connect? | Not here. With diagonals the example has 1 island. |
| May I change the grid? | If yes, visited land can be turned into water. If no, a separate set is needed. |
| How large is the grid? | 90,000 cells. Linear time is easy. Recursion can go 90,000 calls deep. |
| Can the grid be empty? | Not here. The code returns 0 for it. |

## Key idea

This counts connected components. Land cells are the nodes, and neighboring land cells share an edge. Scan the grid. Each land cell that has not been visited starts a new island: count it, then visit the whole island so that none of its cells is counted again.

## Approaches

The grid has m rows and n columns.

| Approach | Function | Time | Space |
|---|---|---|---|
| Explore again from every land cell | not in the file | O((m n)^2) | O(m n) |
| BFS with a visited set | `num_islands` | O(m n) | O(m n) |
| Turn visited land into water | `num_islands_sink` | O(m n) | O(m n) for the stack |
| Union-find | snippet below | close to O(m n) | O(m n) |

**The slow version.** Explore the full island from every land cell, and count it only if the start is its first cell in reading order. This is correct, but an island of k cells is explored k times. A full 300 by 300 grid needs 90,000 * 90,000 = 8.1 billion steps. One shared set of visited cells removes the repeated work.

**BFS or DFS.** Both work, because only the set of visited cells matters, not the order. The recursive version is shorter, but on a large island it passes Python's recursion limit. Both functions here use an explicit queue or stack.

**How large does the queue get?** O(m n) is the safe answer. In an open rectangle the BFS front is a diagonal and holds only about min(m, n) cells, but that does not hold for every island shape.

## Pitfalls

- Comparing with `1` instead of `"1"`.
- Leaving out the `0 <=` part of the bounds check. In Python `grid[-1]` is the last row, so the top edge would connect to the bottom edge without any error.
- Marking a cell when it leaves the queue. Several neighbors can add it before that.
- Building a visited table with `[[False] * cols] * rows`. All rows are then the same list.
- Changing the input without asking.

## Follow-ups

**Return the largest island.** ([LeetCode 695](https://leetcode.com/problems/max-area-of-island/)) Count the cells during each BFS and keep the maximum.

**Split the work across machines.** Cut the grid into tiles, solve each tile, then join the groups that touch along the tile borders with union-find.

## Mock interview

**Interviewer:** You get a grid of the characters `"1"` for land and `"0"` for water. Return the number of islands. Land cells are connected horizontally and vertically.

**Candidate:** So I count groups of land cells that are connected in four directions. The cells are strings, not integers?

**Interviewer:** Strings.

**Candidate:** Two land cells that touch only at a corner are separate islands?

**Interviewer:** Yes.

**Candidate:** And everything outside the grid is water, so the right edge does not connect to the left edge?

**Interviewer:** Correct.

**Candidate:** How large is the grid?

**Interviewer:** Between 1 by 1 and 300 by 300.

**Candidate:** May I change the grid?

**Interviewer:** What would you do in each case?

**Candidate:** If I may, I turn visited land into water and need no extra table. If not, I keep a set of visited cells. The time is the same.

**Interviewer:** Leave the input unchanged.

**Candidate:** Fine. The grid has at most 90,000 cells. I have to read all of them, so linear time is the best I can hope for. Anything quadratic in the number of cells is about 8 billion steps, which is too slow. In Python I will also avoid recursion, because one island can have 90,000 cells and the default limit is 1000 calls.

**Interviewer:** How would you start?

**Candidate:** I see it as counting connected components. A simple version explores the island from every land cell and counts it only if the start is the first cell of that island in reading order. Each island is counted once. But an island with k cells is explored k times, so a grid full of land costs O((m n)^2).

**Interviewer:** How do you remove that waste?

**Candidate:** I share the visited set across the whole scan. When I meet a land cell that is not visited, it must belong to a new island. I add 1 and visit the whole island. Later cells of the same island are skipped. Each cell is handled a constant number of times, so it is O(m n).

**Interviewer:** BFS or DFS?

**Candidate:** Either one. I only need every cell of the island marked, in any order. I will use BFS with a deque.

```python
def num_islands(grid):
    if not grid:
        return 0
    rows, cols = len(grid), len(grid[0])
    visited = set()
    islands = 0
    for start_row in range(rows):
        for start_col in range(cols):
            if (grid[start_row][start_col] != "1"
                    or (start_row, start_col) in visited):
                continue
            islands += 1
            visited.add((start_row, start_col))
            queue = deque([(start_row, start_col)])
            while queue:
                row, col = queue.popleft()
                for dr, dc in DIRECTIONS:
                    r, c = row + dr, col + dc
                    if (0 <= r < rows and 0 <= c < cols
                            and grid[r][c] == "1" and (r, c) not in visited):
                        # mark when queued, or a cell can be queued twice
                        visited.add((r, c))
                        queue.append((r, c))
    return islands
```

`DIRECTIONS` holds the four steps `(1, 0), (-1, 0), (0, 1), (0, -1)`. The `0 <= r` check matters in Python, because a negative index reads from the end of the list and gives no error.

**Interviewer:** Why do you mark a cell when you add it, and not when you remove it?

**Candidate:** Two neighbors can both see the same cell before it is removed. It would then be in the queue twice. The count would still be right, but there would be extra work.

**Interviewer:** Run it on a small grid.

**Candidate:** I take these rows: `110`, `010`, `001`.

- (0,0) is new land. Islands = 1. BFS adds (0,1), and from there (1,1).
- From (1,1), the cells (2,1) and (1,2) are water, so the queue runs empty.
- The scan skips (0,1) and (1,1), which are visited.
- (2,2) is new land. Islands = 2. Its neighbors (1,2) and (2,1) are water.

The answer is 2. The cells (1,1) and (2,2) touch only at a corner.

**Interviewer:** What is the complexity?

**Candidate:** O(m n) time: one scan, and each land cell enters the queue once and looks at four neighbors. O(m n) space for the set and the queue.

**Interviewer:** I have heard that the BFS queue needs only O(min(m, n)).

**Candidate:** That is true for an open rectangle, where the front is a diagonal line. An island with many branches can have more cells at the same distance. I would state O(m n) as the worst case. The visited set needs that much anyway.

**Interviewer:** Which tests would you run?

**Candidate:** One land cell gives 1, one water cell gives 0. All water gives 0. All land at 300 by 300 gives 1 and shows that there is no recursion problem. A checkerboard gives the largest count, half of the cells rounded up when a corner is land. I would add a single row, and islands that touch every edge, to test the bounds.

**Interviewer:** What changes if you may modify the grid?

**Candidate:** I drop the set. When I add a cell, I set it to `"0"`. The bounds check and the test for `"1"` stay the same.

**Interviewer:** Now the grid starts as all water. I turn cells into land one at a time and want the count after each step.

**Candidate:** Running BFS after each of k steps costs O(k m n). Union-find is better. A new cell adds 1 to the count. Then I join it with its land neighbors, at most four. Each join of two different groups subtracts 1. With path compression and union by size, each step is almost constant. I also need to ignore a cell that was already added.

```python
def count_after_each_add(rows, cols, additions):
    parent, count, result = {}, 0, []

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for cell in additions:
        if cell not in parent:
            parent[cell] = cell
            count += 1
            for dr, dc in DIRECTIONS:
                other = (cell[0] + dr, cell[1] + dc)
                if other in parent and find(other) != find(cell):
                    parent[find(other)] = find(cell)
                    count -= 1
        result.append(count)
    return result
```

This version shortens paths in `find`. I would add union by size for the better bound. The problem is [LeetCode 305](https://leetcode.com/problems/number-of-islands-ii/).

**Interviewer:** Last one. The grid is a huge image that does not fit in memory. It arrives one row at a time.

**Candidate:** Connections only cross between neighboring rows, so I keep just the previous row with a group label for each land cell. For the new row, I join each land cell with its left neighbor and with the cell above. The number of islands is the number of land cells minus the number of successful joins. After each row I renumber the labels, so that only those of the current row remain, and memory stays O(n) for n columns.
