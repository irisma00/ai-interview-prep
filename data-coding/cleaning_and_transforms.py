"""Rescale values, handle outliers and gaps, and build features."""
from itertools import accumulate

from descriptive_stats import mean, median, percentile, std


def fit_standardizer(train):
    if train and min(train) == max(train):
        return train[0], 1.0            # no spread: every value maps to 0
    return mean(train), std(train, ddof=0)


def standardize(values, center, scale):
    return [(v - center) / scale for v in values]


def rescale(values, new_low=0.0, new_high=1.0):
    if not values:
        return []
    low, high = min(values), max(values)
    if low == high:
        return [new_low] * len(values)
    return [new_low + (new_high - new_low) * ((v - low) / (high - low))
            for v in values]


def robust_scale(values):
    middle = median(values)
    iqr = percentile(values, 75) - percentile(values, 25)
    if iqr == 0:
        raise ValueError("the middle half of the data has no spread")
    return [(v - middle) / iqr for v in values]


def fit_categories(train):
    return sorted(set(train))


def one_hot(values, categories):
    place = {name: i for i, name in enumerate(categories)}
    rows = []
    for value in values:
        row = [0] * len(categories)
        if value in place:
            row[place[value]] = 1
        rows.append(row)
    return rows


def iqr_fences(values, reach=1.5):
    q1, q3 = percentile(values, 25), percentile(values, 75)
    margin = reach * (q3 - q1)
    return q1 - margin, q3 + margin


def split_outliers(values, reach=1.5):
    """Return the values inside the fences and the values outside them."""
    low, high = iqr_fences(values, reach)
    inside = [v for v in values if low <= v <= high]
    outside = [v for v in values if not low <= v <= high]
    return inside, outside


def fill_gaps(column):
    """Return the filled column and a flag for each filled place."""
    missing = [v is None for v in column]
    if all(missing):
        return list(column), missing
    middle = median([v for v in column if v is not None])
    return [middle if gap else v for v, gap in zip(column, missing)], missing


def moving_average(values, width):
    if width < 1:
        raise ValueError("width must be at least 1")
    totals = [0, *accumulate(values)]
    return [(totals[end] - totals[end - width]) / width
            for end in range(width, len(totals))]


def past_average_fixed(sales, width):
    if width < 1:
        raise ValueError("width must be at least 1")
    features = []
    for day in range(len(sales)):
        window = sales[max(0, day - width):day]
        features.append(sum(window) / len(window) if window else None)
    return features
