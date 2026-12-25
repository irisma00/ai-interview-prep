"""Working code for coding-tasks.md."""
from collections import deque

import numpy as np


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def reverse_linked_list(head):
    previous = None
    while head:
        following = head.next
        head.next = previous
        previous = head
        head = following
    return previous


def reverse_bits(n, width=32):
    if n < 0 or n >> width:
        raise ValueError("n does not fit in width bits")
    result = 0
    for _ in range(width):
        result = (result << 1) | (n & 1)
        n >>= 1
    return result


def square_root(x):
    if x < 0:
        raise ValueError("x must not be negative")
    if x == 0:
        return 0.0
    guess = max(x, 1.0)
    while True:
        better = (guess + x / guess) / 2
        if not better < guess:
            return guess
        guess = better


def integral_image(image):
    rows, cols = len(image), len(image[0])
    table = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            table[r + 1][c + 1] = (
                image[r][c] + table[r][c + 1] + table[r + 1][c] - table[r][c]
            )
    return table


def region_sum(table, top, left, bottom, right):
    """Sum of rows top..bottom and columns left..right, both ends included."""
    return (
        table[bottom + 1][right + 1]
        - table[top][right + 1]
        - table[bottom + 1][left]
        + table[top][left]
    )


def connected_components(grid, connectivity=4):
    """Return (labels, count). Zero cells are background and keep label 0."""
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if connectivity == 8:
        steps += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    rows, cols = len(grid), len(grid[0])
    labels = [[0] * cols for _ in range(rows)]
    count = 0
    for r in range(rows):
        for c in range(cols):
            if not grid[r][c] or labels[r][c]:
                continue
            count += 1
            labels[r][c] = count
            queue = deque([(r, c)])
            while queue:
                y, x = queue.popleft()
                for dy, dx in steps:
                    ny, nx = y + dy, x + dx
                    if (0 <= ny < rows and 0 <= nx < cols
                            and grid[ny][nx] and not labels[ny][nx]):
                        labels[ny][nx] = count
                        queue.append((ny, nx))
    return labels, count


def nms(boxes, scores, iou_threshold=0.5):
    """Return indices of kept boxes, best score first. Box: x1, y1, x2, y2."""
    boxes = np.asarray(boxes, dtype=float).reshape(-1, 4)
    x1, y1, x2, y2 = boxes.T
    areas = (x2 - x1) * (y2 - y1)
    order = np.argsort(-np.asarray(scores, dtype=float), kind="stable")
    keep = []
    while order.size:
        best, rest = order[0], order[1:]
        keep.append(int(best))
        width = np.minimum(x2[best], x2[rest]) - np.maximum(x1[best], x1[rest])
        top = np.maximum(y1[best], y1[rest])
        height = np.minimum(y2[best], y2[rest]) - top
        overlap = np.maximum(width, 0) * np.maximum(height, 0)
        union = areas[best] + areas[rest] - overlap
        order = rest[overlap <= iou_threshold * union]
    return keep


def receptive_field(layers):
    """layers: (kernel, stride) pairs from input to output."""
    field, jump = 1, 1
    for kernel, stride in layers:
        field += (kernel - 1) * jump
        jump *= stride
    return field


class SparseMatrix:
    def __init__(self, rows, cols):
        self.shape = (rows, cols)
        self.data = {}  # row -> {col: non-zero value}

    def _check(self, r, c):
        if not (0 <= r < self.shape[0] and 0 <= c < self.shape[1]):
            raise IndexError("index out of range")

    def __getitem__(self, key):
        r, c = key
        self._check(r, c)
        return self.data.get(r, {}).get(c, 0)

    def __setitem__(self, key, value):
        r, c = key
        self._check(r, c)
        if value != 0:
            self.data.setdefault(r, {})[c] = value
        elif c in self.data.get(r, {}):
            del self.data[r][c]
            if not self.data[r]:
                del self.data[r]

    def __add__(self, other):
        if self.shape != other.shape:
            raise ValueError("shapes differ")
        result = SparseMatrix(*self.shape)
        for matrix in (self, other):
            for r, row in matrix.data.items():
                for c, value in row.items():
                    result[r, c] += value
        return result

    def __matmul__(self, other):
        if self.shape[1] != other.shape[0]:
            raise ValueError("inner sizes differ")
        result = SparseMatrix(self.shape[0], other.shape[1])
        for r, row in self.data.items():
            for k, left in row.items():
                for c, right in other.data.get(k, {}).items():
                    result[r, c] += left * right
        return result
