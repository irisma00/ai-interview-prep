# Coding tasks

The code is in [ml_coding_tasks.py](ml_coding_tasks.py) and its tests are in [test_ml_coding_tasks.py](test_ml_coding_tasks.py).

## Reverse a linked list in place
<!-- id: ml-code-reverse-list | related: ml-code-reverse-bits -->

**Task:** Turn the links of a singly linked list around without building a new list. Return the new head.

Walk the list once. At each node, save the next node, point the current one backward, and move on. The saved pointer matters: without it the rest of the list is lost.

```python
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
```

**Cost:** O(n) time. The extra space is constant.

**Example:** 1 → 2 → 3 becomes 3 → 2 → 1. An empty list returns `None`.

**Follow-ups:**

- *"Can you do it with recursion?"* Yes, but it uses O(n) stack space and fails on long lists in Python.

## Reverse the bits of a number
<!-- id: ml-code-reverse-bits | related: ml-code-reverse-list -->

**Task:** Reverse the order of the bits of a non-negative integer with a fixed width.

Take the lowest bit of the input and push it onto the right side of the result. Repeat for the full width, so that leading zeros become trailing zeros.

```python
def reverse_bits(n, width=32):
    if n < 0 or n >> width:
        raise ValueError("n does not fit in width bits")
    result = 0
    for _ in range(width):
        result = (result << 1) | (n & 1)
        n >>= 1
    return result
```

**Cost:** O(width) time, O(1) space.

**Example:** `reverse_bits(0b1011, 4)` returns `0b1101`. `reverse_bits(1)` returns 2,147,483,648, which is $2^{31}$.

**Follow-ups:**

- *"What if you call it millions of times?"* Precompute the reverse of all 256 byte values. Then look up the bytes and swap their order.
- *"And if the input is a string of 0 and 1?"* Then `s[::-1]` is enough.

## Compute a square root with basic arithmetic
<!-- id: ml-code-square-root | related: ml-gradient-descent -->

**Task:** Write a square root function that uses only addition, multiplication, division and comparison.

Use Newton's method on $g^2 - x = 0$. It replaces the guess $g$ by the average of $g$ and $x / g$. Starting at or above the true root, the guesses only go down, so stop when they no longer do. This avoids choosing a tolerance.

```python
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
```

**Cost:** Close to the root, the number of correct digits about doubles at each step. A bad start adds about one step for each halving.

**Example:** For x = 2 the guesses go 2, 1.5, 1.41667, 1.414216, and then reach 1.414214.

**Follow-ups:**

- *"Why start at max(x, 1)?"* For x below 1 the root is larger than x. Starting at 1 keeps the first guess at or above the root.
- *"What is another method?"* Binary search between 0 and max(x, 1). It is simple but gains only one bit per step.

## Build an integral image and query region sums
<!-- id: ml-code-integral-image | related: ml-code-connected-components, ml-convolution -->

**Task:** Prepare a 2D grid so that the sum of any rectangle can be read in constant time.

Each table cell holds the sum of everything above and to the left of it. An extra row and column of zeros removes the edge cases. For a rectangle, take the large sum, subtract the part above and the part to the left, and add back the corner that was subtracted twice.

```python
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
```

**Cost:** O(rows × columns) to build, O(1) per query.

**Example:** For `[[1, 2, 3], [4, 5, 6]]`, the sum of the last two columns is 2 + 3 + 5 + 6 = 16. `region_sum(table, 0, 1, 1, 2)` returns 16.

**Follow-ups:**

- *"Where is this used?"* In fast box blurs and in the Viola-Jones face detector, which needs many rectangle sums.
- *"What can go wrong with large images?"* The sums can overflow 32-bit integers in languages with fixed sizes. Use 64 bits.

## Label connected components in a binary image
<!-- id: ml-code-connected-components | related: ml-code-integral-image, ml-encoder-decoder -->

**Task:** Give every group of touching non-zero cells its own label and return the number of groups.

Scan the grid. At each unlabeled foreground cell, start a new label and spread it with breadth-first search. Set the label when a cell enters the queue, not when it leaves, so that no cell is queued twice.

```python
from collections import deque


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
```

**Cost:** O(rows × columns) time and space.

**Example:** The grid below has 4 components with 4 neighbors and 2 components with 8 neighbors, where diagonals count.

```
1 1 0 0
0 0 1 0
1 0 0 1
```

**Follow-ups:**

- *"Why not recursion?"* One large region can pass Python's recursion limit.
- *"What if the image does not fit in memory?"* Use the two-pass method with union-find. It needs only the previous row while scanning, plus a table of merged labels.

## Implement non-maximum suppression
<!-- id: ml-code-nms | related: ml-rcnn, ml-precision-recall -->

**Task:** A detector returns many overlapping boxes with scores. Keep the best box for each object.

Sort by score. Keep the top box, remove every box that overlaps it by more than a threshold, and repeat. Overlap is measured by IoU: the shared area divided by the combined area.

```python
import numpy as np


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
```

**Cost:** O(n log n) to sort plus O(n × k) for k kept boxes. The worst case is O(n²). NumPy handles the inner loop.

**Example:** Boxes (0, 0, 10, 10) and (1, 1, 11, 11) share 81 of 119 units of area, so their IoU is 0.68. At a threshold of 0.5 only the higher score survives. At 0.7 both stay.

**Follow-ups:**

- *"How do you handle several classes?"* Run it for each class. A common trick shifts the boxes of each class by a large offset, so that one call handles all classes.
- *"When does it fail?"* In crowds, where two real objects overlap a lot. Soft-NMS lowers the scores of overlapping boxes instead of removing them.
- *"How do you make it faster?"* Drop low scores first, keep only the top few thousand boxes, or use a spatial grid so that only nearby boxes are compared.

## Compute the receptive field of a CNN
<!-- id: ml-code-receptive-field | related: ml-convolution, ml-small-kernels -->

**Task:** Given the kernel size and stride of each layer of a 1D CNN, find how many input positions can affect one output unit.

Track two numbers: the field so far, and the jump, which is the distance in the input between two neighboring units of the current layer. Each layer adds $(k - 1) \times \text{jump}$ to the field. Then its stride multiplies the jump.

```python
def receptive_field(layers):
    """layers: (kernel, stride) pairs from input to output."""
    field, jump = 1, 1
    for kernel, stride in layers:
        field += (kernel - 1) * jump
        jump *= stride
    return field
```

**Cost:** O(number of layers).

**Example:** Three layers with kernel 3 and stride 1 give 7. A 3-wide layer, a 2-wide pooling with stride 2 and another 3-wide layer give 1 + 2 + 1 + 4 = 8.

**Follow-ups:**

- *"Does the stride of the last layer matter?"* No. It only changes the jump for layers after it.
- *"How do you add dilation d?"* Replace $k - 1$ by $d(k - 1)$.
- *"Is the whole field equally important?"* No. Pixels near the center have more paths to the output, so the effective field is smaller.

## Write a sparse matrix class
<!-- id: ml-code-sparse-matrix | related: ml-text-features, ml-categorical-encoding -->

**Task:** Store a matrix that is mostly zeros, with reading, writing, addition and multiplication, and without storing the zeros.

Keep a dictionary of rows, where each row maps a column to its value. A missing entry reads as 0, and writing 0 deletes the entry. Multiplication visits only pairs of non-zero values.

```python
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
```

**Cost:** Memory grows with the number of non-zero values. Reading and writing take O(1) on average.

**Example:** A 10,000 × 10,000 matrix with 50,000 non-zero values stores 50,000 entries instead of 100 million.

**Follow-ups:**

- *"What is CSR?"* Compressed sparse row: one array of values, one of their columns, and one that marks where each row starts. It is compact and fast for row access and matrix-vector products, but slow to change.
- *"Which format when?"* Build with a dictionary or a list of coordinates, then convert to CSR for the math. SciPy works this way.
