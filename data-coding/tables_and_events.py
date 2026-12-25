"""Joins, duplicates, sessions and summaries for lists of rows."""


def left_join(left, right, key):
    by_key = {}
    for row in right:
        by_key.setdefault(row[key], []).append(row)
    nothing = {field: None for row in right for field in row}
    joined = []
    for row in left:
        for match in by_key.get(row[key], [nothing]):
            # listed twice: left fields come first and also win a name clash
            joined.append({**row, **match, **row})
    return joined


def keep_newest(rows, key, time):
    newest = {}
    for row in rows:
        held = newest.get(row[key])
        if held is None or row[time] >= held[time]:
            newest[row[key]] = row
    return list(newest.values())


def sessions(events, max_gap=30):
    result = []
    for user, minute in sorted(events):
        last = result[-1] if result else None
        if last and last[0] == user and minute - last[2] <= max_gap:
            last[2] = minute
            last[3] += 1
        else:
            result.append([user, minute, minute, 1])
    return [tuple(session) for session in result]


def average_by(rows, group, field):
    running = {}
    for row in rows:
        entry = running.setdefault(row[group], [0, 0])
        entry[0] += row[field]
        entry[1] += 1
    return {name: total / count for name, (total, count) in running.items()}


LEAF_CHECKS = [     # camera, sick in truth, sick by the model
    ("phone", 1, 1), ("drone", 0, 1), ("tripod", 0, 0), ("drone", 1, 1),
    ("phone", 0, 0), ("drone", 0, 1), ("phone", 1, 0), ("tripod", 1, 1),
    ("drone", 0, 0), ("tripod", 0, 0), ("phone", 0, 0), ("drone", 0, 1),
]


def error_report(checks):
    """Per group: name, rows, share correct, misses, false alarms. Worst share
    first."""
    groups = {}
    for name, truth, guess in checks:
        groups.setdefault(name, []).append((truth, guess))
    report = []
    for name, pairs in groups.items():
        misses, false_alarms = pairs.count((1, 0)), pairs.count((0, 1))
        share = 1 - (misses + false_alarms) / len(pairs)
        report.append((name, len(pairs), share, misses, false_alarms))
    report.sort(key=lambda line: line[2])
    return report
