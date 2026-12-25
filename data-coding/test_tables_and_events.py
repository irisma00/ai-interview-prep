import random

import tables_and_events as te


def test_average_by():
    rows = [{"kind": "x", "t": 1}, {"kind": "y", "t": 5}, {"kind": "x", "t": 2}]
    assert te.average_by(rows, "kind", "t") == {"x": 1.5, "y": 5.0}
    assert te.average_by([], "kind", "t") == {}


def test_error_report():
    report = te.error_report(te.LEAF_CHECKS)
    assert sum(rows for _, rows, *_ in report) == 12
    assert sum(misses for *_, misses, _ in report) == 1
    assert sum(alarms for *_, alarms in report) == 3
    assert te.error_report([("a", 1, 1), ("b", 1, 0)]) == [("b", 1, 0.0, 1, 0), ("a", 1, 1.0, 0, 0)]
    assert te.error_report([]) == []


def test_join_matches_nested_loops():
    rng = random.Random(3)
    left = [{"k": rng.randint(0, 6), "x": i} for i in range(15)]
    right = [{"k": rng.randint(0, 6), "y": i} for i in range(8)]
    expected = []
    for row in left:
        hits = [other for other in right if other["k"] == row["k"]]
        expected += [{"k": row["k"], "x": row["x"], "y": hit["y"]} for hit in hits or [{"y": None}]]
    assert te.left_join(left, right, "k") == expected


def test_join_edges():
    assert te.left_join([], [{"k": 1}], "k") == []
    assert te.left_join([{"k": 1}], [], "k") == [{"k": 1}]
    assert te.left_join([{"k": 1, "v": 2}], [{"k": 1, "v": 9}], "k") == [{"k": 1, "v": 2}]
    assert te.left_join([{"k": 7}], [{"k": 7.0, "v": 9}], "k") == [{"k": 7, "v": 9}]
    assert te.left_join([{"k": 7}], [{"k": "7", "v": 9}], "k") == [{"k": 7, "v": None}]


def test_keep_newest():
    rng = random.Random(4)
    rows = [{"id": rng.randint(0, 5), "at": rng.randint(0, 20), "n": i} for i in range(60)]
    expected = {}
    for row in sorted(rows, key=lambda row: row["at"]):         # stable: the later row wins a tie
        expected[row["id"]] = row
    found = {row["id"]: row for row in te.keep_newest(rows, "id", "at")}
    assert found == expected
    assert te.keep_newest([], "id", "at") == []


def test_sessions():
    events = [("b", 200), ("a", 0), ("a", 30), ("a", 61), ("b", 62)]
    assert te.sessions(events) == [("a", 0, 30, 2), ("a", 61, 61, 1), ("b", 62, 62, 1), ("b", 200, 200, 1)]
    assert te.sessions(events, max_gap=31) == [("a", 0, 61, 3), ("b", 62, 62, 1), ("b", 200, 200, 1)]
    assert te.sessions([]) == []
    # a user change with a jump back in time opens a session
    assert len(te.sessions([("a", 95), ("b", 8)])) == 2
