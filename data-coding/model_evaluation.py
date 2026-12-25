"""Data splits, and scores for classifiers and regressors."""
import math
import random
from collections import Counter


def train_test_split(features, labels, test_share=0.25, seed=0):
    """Return two lists of (feature, label) pairs: train and test."""
    if len(features) != len(labels):
        raise ValueError("features and labels must have the same length")
    pairs = list(zip(features, labels))
    random.Random(seed).shuffle(pairs)
    cut = round(len(pairs) * test_share)
    return pairs[cut:], pairs[:cut]


def stratified_split(labels, test_share=0.25, seed=0):
    """Return the row numbers of the training part and the test part."""
    if not 0 < test_share < 1:
        raise ValueError("test_share must be between 0 and 1")
    rng = random.Random(seed)
    rows_of = {}
    for row, label in enumerate(labels):
        rows_of.setdefault(label, []).append(row)
    train, test = [], []
    for rows in rows_of.values():
        rng.shuffle(rows)
        cut = round(len(rows) * test_share)
        test += rows[:cut]
        train += rows[cut:]
    rng.shuffle(train)
    rng.shuffle(test)
    return train, test


def k_fold(n, k, seed=None):
    """Return k pairs of row numbers: (train, held out)."""
    if not 2 <= k <= n:
        raise ValueError("k must be from 2 to n")
    order = list(range(n))
    if seed is not None:
        random.Random(seed).shuffle(order)
    folds = []
    for fold in range(k):
        train = [row for place, row in enumerate(order) if place % k != fold]
        folds.append((train, order[fold::k]))
    return folds


def ratio(part, whole):
    return part / whole if whole else 0.0


def precision_recall_f1(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("the lists must have the same length")
    cells = Counter(zip(actual, predicted))
    hits, false_alarms, misses = cells[1, 1], cells[0, 1], cells[1, 0]
    return (ratio(hits, hits + false_alarms),
            ratio(hits, hits + misses),
            ratio(2 * hits, 2 * hits + false_alarms + misses))


def confusion_table(actual, predicted):
    """Return {true class: {predicted class: count}} with every class in both
    places."""
    if len(actual) != len(predicted):
        raise ValueError("the lists must have the same length")
    classes = sorted({*actual, *predicted})
    cells = Counter(zip(actual, predicted))
    return {true: {guess: cells[true, guess] for guess in classes}
            for true in classes}


def table_accuracy(table):
    everything = sum(sum(row.values()) for row in table.values())
    return ratio(sum(table[c][c] for c in table), everything)


def class_scores(table):
    """Return {class: (precision, recall, F1)}."""
    scores = {}
    for c in table:
        hits = table[c][c]
        truly_c = sum(table[c].values())
        called_c = sum(row[c] for row in table.values())
        scores[c] = (ratio(hits, called_c), ratio(hits, truly_c),
                     ratio(2 * hits, called_c + truly_c))
    return scores


def macro_f1(scores):
    return ratio(sum(f1 for _, _, f1 in scores.values()), len(scores))


def accuracy_by_class_fixed(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("the lists must have the same length")
    seen, right = {}, {}
    for truth, guess in zip(actual, predicted):
        seen[truth] = seen.get(truth, 0) + 1
        right[truth] = right.get(truth, 0) + (truth == guess)
    return {name: right[name] / seen[name] for name in seen}


def calibration_table(labels, chances, bins=5):
    """Per filled bin: rows, mean predicted chance, share of positives."""
    if not labels or len(labels) != len(chances):
        raise ValueError("need two non-empty lists of equal length")
    if not all(0 <= chance <= 1 for chance in chances):
        raise ValueError("chances must be from 0 to 1")
    cells = [[] for _ in range(bins)]
    for label, chance in zip(labels, chances):
        cells[min(int(chance * bins), bins - 1)].append((chance, label))
    return [(len(cell), sum(c for c, _ in cell) / len(cell),
             sum(y for _, y in cell) / len(cell)) for cell in cells if cell]


def calibration_error(labels, chances, bins=5):
    table = calibration_table(labels, chances, bins)
    rows = sum(size for size, _, _ in table)
    return sum(size * abs(said - real) for size, said, real in table) / rows


def regression_errors(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("need two non-empty lists of equal length")
    misses = [a - p for a, p in zip(actual, predicted)]
    mae = sum(abs(m) for m in misses) / len(misses)
    mse = sum(m * m for m in misses) / len(misses)
    return {"mae": mae, "mse": mse, "rmse": math.sqrt(mse)}
