"""Last Day Where You Can Still Cross:
https://leetcode.com/problems/last-day-where-you-can-still-cross/

One cell floods per day. N = rows * cols = number of cells.
"""
from collections import deque

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _can_cross(flood_day, day):
    """Is there a top to bottom path of cells that are still dry after `day`
    days?"""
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


def _flood_days(rows, cols, cells):
    flood_day = [[0] * cols for _ in range(rows)]
    for day, (r, c) in enumerate(cells, start=1):
        flood_day[r - 1][c - 1] = day  # the input counts from 1
    return flood_day


def latest_day_brute(rows, cols, cells):
    """Test each day in turn. O(N^2) time, O(N) space."""
    flood_day = _flood_days(rows, cols, cells)
    day = 0
    while _can_cross(flood_day, day + 1):
        day += 1
    return day


def latest_day_binary_search(rows, cols, cells):
    """Once the way is blocked it stays blocked, so binary search the day.
    O(N log N) time, O(N) space."""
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


def latest_day_to_cross(rows, cols, cells):
    """Go backward in time, drying cells with union-find, until top and bottom
    connect. O(N log N) time."""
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
