"""Number of Islands: https://leetcode.com/problems/number-of-islands/

Cells are the strings "1" (land) and "0" (water). m x n grid.
"""
from collections import deque

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def num_islands(grid):
    """BFS from each unvisited land cell.
    O(m * n) time, O(m * n) space. Leaves the grid unchanged."""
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


def num_islands_sink(grid):
    """Turn visited land into water instead of using a set. Changes the input.
    O(m * n) time."""
    if not grid:
        return 0
    rows, cols = len(grid), len(grid[0])
    islands = 0
    for start_row in range(rows):
        for start_col in range(cols):
            if grid[start_row][start_col] != "1":
                continue
            islands += 1
            grid[start_row][start_col] = "0"
            stack = [(start_row, start_col)]
            while stack:
                row, col = stack.pop()
                for dr, dc in DIRECTIONS:
                    r, c = row + dr, col + dc
                    if 0 <= r < rows and 0 <= c < cols and grid[r][c] == "1":
                        grid[r][c] = "0"
                        stack.append((r, c))
    return islands
