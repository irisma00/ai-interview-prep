import math
import random

import numpy as np
import pytest
from ml_coding_tasks import (
    Node, SparseMatrix, connected_components, integral_image, nms,
    receptive_field, region_sum, reverse_bits, reverse_linked_list, square_root,
)


@pytest.mark.parametrize("values", [[], [1], [1, 2], [3, 1, 4, 1, 5]])
def test_reverse_linked_list(values):
    head = None
    for value in reversed(values):
        head = Node(value, head)
    node, seen = reverse_linked_list(head), []
    while node:
        seen.append(node.value)
        node = node.next
    assert seen == values[::-1]


def test_reverse_bits():
    assert reverse_bits(0b1011, 4) == 0b1101
    assert reverse_bits(1) == 1 << 31
    for n in range(256):
        assert reverse_bits(n, 8) == int(f"{n:08b}"[::-1], 2)
    for bad in (-1, 16):
        with pytest.raises(ValueError):
            reverse_bits(bad, 4)


def test_square_root():
    assert square_root(0) == 0
    rng = random.Random(0)
    values = [1, 2, 9, 0.25, 1e-300, 1e300] + [
        10 ** rng.uniform(-20, 20) for _ in range(500)]
    for x in values:
        assert square_root(x) == pytest.approx(math.sqrt(x), rel=1e-14)
    assert square_root(math.inf) == math.inf
    with pytest.raises(ValueError):
        square_root(-1)


def test_integral_image():
    assert region_sum(integral_image([[1, 2, 3], [4, 5, 6]]), 0, 1, 1, 2) == 16
    image = np.random.default_rng(0).integers(-5, 9, (5, 6))
    table = integral_image(image.tolist())
    for top in range(5):
        for bottom in range(top, 5):
            for left in range(6):
                for right in range(left, 6):
                    expected = image[top:bottom + 1, left:right + 1].sum()
                    assert region_sum(table, top, left, bottom, right) == expected


def test_connected_components():
    grid = [[1, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 1]]
    labels, count = connected_components(grid)
    assert count == 4
    assert labels == [[1, 1, 0, 0], [0, 0, 2, 0], [3, 0, 0, 4]]
    assert connected_components(grid, 8)[1] == 2
    assert connected_components([[0, 0]])[1] == 0
    # A region this long would break a recursive version.
    assert connected_components([[1] * 5000])[1] == 1


def test_nms():
    boxes = [[0, 0, 10, 10], [1, 1, 11, 11], [20, 20, 30, 30]]
    assert nms(boxes, [0.8, 0.9, 0.7]) == [1, 2]
    assert nms(boxes, [0.8, 0.9, 0.7], iou_threshold=0.7) == [1, 0, 2]
    assert nms([], []) == []


def slow_nms(boxes, scores, threshold):
    def iou(a, b):
        w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
        h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
        area = lambda t: (t[2] - t[0]) * (t[3] - t[1])
        return w * h / (area(a) + area(b) - w * h)

    keep = []
    for i in sorted(range(len(boxes)), key=lambda i: -scores[i]):
        if all(iou(boxes[i], boxes[j]) <= threshold for j in keep):
            keep.append(i)
    return keep


def test_nms_matches_slow_version():
    rng = random.Random(0)
    for _ in range(100):
        boxes = []
        for _ in range(20):
            x, y = rng.uniform(0, 20), rng.uniform(0, 20)
            boxes.append([x, y, x + rng.uniform(1, 15), y + rng.uniform(1, 15)])
        scores = [rng.random() for _ in boxes]
        assert nms(boxes, scores, 0.3) == slow_nms(boxes, scores, 0.3)


def traced_field(layers):
    """Follow one output unit back and collect every input it touches."""
    units = {0}
    for kernel, stride in reversed(layers):
        units = {u * stride + k for u in units for k in range(kernel)}
    return max(units) - min(units) + 1


def test_receptive_field():
    assert receptive_field([]) == 1
    assert receptive_field([(3, 1)] * 3) == 7
    assert receptive_field([(3, 1), (2, 2), (3, 1)]) == 8
    rng = random.Random(0)
    for _ in range(200):
        layers = [(rng.randint(1, 5), rng.randint(1, 3)) for _ in range(4)]
        assert receptive_field(layers) == traced_field(layers)


def to_dense(matrix):
    rows, cols = matrix.shape
    return [[matrix[r, c] for c in range(cols)] for r in range(rows)]


def from_dense(values):
    matrix = SparseMatrix(len(values), len(values[0]))
    for r, row in enumerate(values):
        for c, value in enumerate(row):
            matrix[r, c] = int(value)
    return matrix


def test_sparse_matrix():
    rng = np.random.default_rng(0)
    for _ in range(30):
        a, b = (rng.integers(-1, 2, (4, 5)) for _ in range(2))
        c = rng.integers(-1, 2, (5, 3))
        assert to_dense(from_dense(a) + from_dense(b)) == (a + b).tolist()
        assert to_dense(from_dense(a) @ from_dense(c)) == (a @ c).tolist()


def test_sparse_matrix_drops_zeros_and_checks_bounds():
    matrix = SparseMatrix(2, 2)
    matrix[0, 1] = 5
    matrix[0, 1] = 0
    matrix[1, 1] = 0
    assert matrix.data == {}
    with pytest.raises(IndexError):
        matrix[2, 0]
    with pytest.raises(ValueError):
        matrix + SparseMatrix(1, 2)
    with pytest.raises(ValueError):
        matrix @ SparseMatrix(3, 2)
