"""Swim in Rising Water: https://leetcode.com/problems/swim-in-rising-water/

n x n grid of distinct heights 0 .. n*n - 1. Find the path from the top left
to the bottom right
whose highest cell is as low as possible.
"""
import heapq

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def can_reach(grid, water):
    """Can we cross using only cells of height <= water?"""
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


def swim_brute(grid):
    """Raise the water one step at a time. O(n^4) time."""
    water = 0
    while not can_reach(grid, water):
        water += 1
    return water


def swim_binary_search(grid):
    """More water never blocks a path, so binary search the level.
    O(n^2 log n) time."""
    low, high = 0, len(grid) ** 2 - 1
    while low < high:
        middle = (low + high) // 2
        if can_reach(grid, middle):
            high = middle
        else:
            low = middle + 1
    return low


def swim_union_find(grid):
    """Flood cells in height order and join neighbors until the corners meet.
    O(n^2 log n) time, O(n^2) space."""
    n = len(grid)
    position = {grid[r][c]: (r, c) for r in range(n) for c in range(n)}
    parent = list(range(n * n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for water in range(n * n):
        row, col = position[water]
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if 0 <= r < n and 0 <= c < n and grid[r][c] <= water:
                parent[find(r * n + c)] = find(row * n + col)
        if find(0) == find(n * n - 1) and water >= grid[0][0]:
            return water


def swim_in_water(grid):
    """Dijkstra where a path costs its highest cell.
    O(n^2 log n) time, O(n^2) space."""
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
