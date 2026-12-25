# Tables and events

Combine, clean and summarize rows that are stored as dictionaries or tuples. Code: [`tables_and_events.py`](tables_and_events.py).

## How do you join two tables by a key?
<!-- id: dc-join | related: dc-keep-newest, dc-group-mean, lc-1 -->

**Task:** Two tables are lists of dictionaries. For each row of the left table, add the fields of the matching rows of the right table. Keep left rows without a match.

```python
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
```

```pycon
>>> loans = [{"book": 7, "days": 12}, {"book": 9, "days": 3}, {"book": 7, "days": 30}]
>>> books = [{"book": 7, "title": "Emma"}, {"book": 8, "title": "Ulysses"}]
>>> for row in left_join(loans, books, "book"):
...     print(row)
{'book': 7, 'days': 12, 'title': 'Emma'}
{'book': 9, 'days': 3, 'title': None}
{'book': 7, 'days': 30, 'title': 'Emma'}
```

**How it works:** This is a hash join. Put one table into a dictionary by key, then look up each row of the other. For n and m rows it costs O(n + m) plus the size of the result. Comparing every pair costs O(n * m).

**Edge cases:**
- A key that occurs twice on the right produces two result rows. A sum over the left fields then counts that row twice.
- Text and numbers never match: 7 and "7" are different keys. Convert both sides first. Numbers match by value, so 7 finds 7.0, and 1 even finds `True`.
- An empty right table has no rows to read field names from. The left rows then come back unchanged, without `None` fields.
- `None` equals `None` here, so rows with missing keys match each other. In SQL they do not.
- Both tables may have a field of the same name. Here the left value wins without a warning, so rename such fields before the join.

**Follow-ups:**
- *How do you notice duplicate rows after a join?* Compare the number of rows before and after. If the right key should be unique, check that first. pandas does it with `validate="many_to_one"`.
- *Both tables are too large for memory. What now?* Sort both by the key and walk through them together, or split both by a hash of the key and join part by part.
- *How do you get an inner join?* Use an empty list in place of `[nothing]`, and rows without a match disappear.

**Mock interview:**

**Interviewer:** Add the book title to each loan. The titles are in a second table.

**Candidate:** Can a loan have a book that is not in the second table? And is each book listed once?

**Interviewer:** Some are missing. Each book should be listed once.

**Candidate:** I build a dictionary from book number to rows, then go through the loans. A loan without a match stays, with `None` as its title.

**Interviewer:** "Should be listed once", I said. Your code keeps a list per key.

**Candidate:** On purpose. If a book is listed twice, a plain dictionary would silently keep the last one. With the list, the loan appears twice, and a check of the row count shows it.

**Interviewer:** After the join, the total of loan days went up. Why?

**Candidate:** That is the duplicate. A loan of 30 days that matches two rows adds 60. I would find the repeated keys on the right, decide which row is valid, and join again.

**Interviewer:** 10 million loans and 5,000 books: which table goes into the dictionary?

**Candidate:** The books. The dictionary must fit in memory, and the loans can be read one at a time from disk.

## How do you keep only the newest row per key?
<!-- id: dc-keep-newest | related: dc-join, dc-group-mean, dc-sessions -->

**Task:** A table holds several versions of the same customer. Return the latest version of each.

```python
def keep_newest(rows, key, time):
    newest = {}
    for row in rows:
        held = newest.get(row[key])
        if held is None or row[time] >= held[time]:
            newest[row[key]] = row
    return list(newest.values())
```

```pycon
>>> versions = [
...     {"id": "a", "city": "Lyon", "at": "2024-03-01"},
...     {"id": "b", "city": "Oslo", "at": "2024-01-15"},
...     {"id": "a", "city": "Nice", "at": "2024-06-20"},
...     {"id": "a", "city": "Metz", "at": "2024-02-11"},
... ]
>>> for row in keep_newest(versions, "id", "at"):
...     print(row)
{'id': 'a', 'city': 'Nice', 'at': '2024-06-20'}
{'id': 'b', 'city': 'Oslo', 'at': '2024-01-15'}
```

**How it works:** The dictionary holds the best row seen so far for each key. A row replaces it if it is at least as new. One pass, O(n) time, and memory for one row per key. Sorting by time first also works, but costs O(n log n).

**Edge cases:**
- On a tie the later row in the file wins, because of `>=`. Decide this together with the data owner.
- Dates as text compare correctly only in the form year, month, day with leading zeros. "9 May" comes after "10 May" as text.
- Times from different time zones must be converted to one zone first.
- The result follows the first appearance of each key, not the time.

**Follow-ups:**
- *How do you write it in SQL?* Number the rows with `ROW_NUMBER() OVER (PARTITION BY id ORDER BY at DESC)` and keep number 1.
- *And in pandas?* `df.sort_values("at").drop_duplicates("id", keep="last")`.
- *What if the newest row has an empty city?* Then "newest row" and "newest known value per field" are different tasks. For the second, update field by field and skip empty values.

**Mock interview:**

**Interviewer:** The customer table has duplicates. Keep the current row for each.

**Candidate:** What makes a row current: the largest timestamp, or the position in the file?

**Interviewer:** The timestamp.

**Candidate:** I go through the rows with a dictionary from customer to best row so far. If a row is newer than the one I hold, it takes the place.

**Interviewer:** The file is already sorted by time. Can you simplify?

**Candidate:** Yes, `{row["id"]: row for row in rows}` keeps the last row per key. It depends on the order, though. One late row would break it without an error, so I prefer the comparison.

**Interviewer:** Two rows of one customer have the same time and different cities.

**Candidate:** The timestamp cannot decide. My code takes the later one in the file. If there is a version number, I compare the pair of time and version. I would also count such cases, since they can point to a problem upstream.

**Interviewer:** We train a model on these customers to predict who left in April.

**Candidate:** Then the newest row is the wrong one. A row from June knows things that nobody knew in April. I need the newest row before the prediction date, so I filter by time first.

## How do you group events into sessions?
<!-- id: dc-sessions | related: dc-keep-newest, dc-group-mean -->

**Task:** Each event is a user and a minute. A user's session ends when nothing happens for more than 30 minutes. Return user, start, end and number of events for each session.

```python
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
```

```pycon
>>> clicks = [("kim", 5), ("lee", 8), ("kim", 20), ("kim", 50), ("kim", 95), ("lee", 9)]
>>> sessions(clicks)
[('kim', 5, 50, 3), ('kim', 95, 95, 1), ('lee', 8, 9, 2)]
```

**How it works:** Sorting puts the events of one user next to each other, in order of time. Then each event only has to be compared with the one before it: same user and a small gap extends the session, anything else opens a new one. The sort costs O(n log n), the loop O(n).

**Edge cases:**
- The gap counts from the last event, not from the start. The first session above lasts 45 minutes, although the limit is 30.
- A gap of exactly 30 minutes still belongs to the session here. Write down which side the limit is on.
- A session with one event has length 0. The real time on the page is unknown.

**Follow-ups:**
- *How do you do it in SQL?* Get the previous time with `LAG` per user, mark a row with 1 if the gap is too large, and take a running sum of the marks. The sum is the session number.
- *Events arrive live. How do you know that a session is over?* Only after 30 quiet minutes. Keep the open session per user and close it with a timer. Late events need an extra waiting time.
- *Why 30 minutes?* It is a convention in web analytics. Plot the gaps between events: often there is a valley between short and long gaps, and the limit belongs there.

**Mock interview:**

**Interviewer:** From click logs, compute the number of sessions per user.

**Candidate:** What ends a session?

**Interviewer:** 30 minutes without a click.

**Candidate:** I sort by user and time. Then I compare each click with the previous one. If the user is the same and the gap is at most 30 minutes, the click belongs to the open session. If not, a new one starts.

**Interviewer:** Kim clicks at 5, 20, 50 and 95.

**Candidate:** The gaps are 15, 30 and 45. The first two stay within the limit, the third does not. So there are two sessions, 5 to 50 and 95 alone.

**Interviewer:** What if you forget to compare the user?

**Candidate:** Then Lee's first click could be added to Kim's session. In this data the time jumps back from 95 to 8, so the gap is negative and passes the check. A test with two users finds it.

**Interviewer:** We changed the limit to 60 minutes, and the average session got longer. Do people like the site more?

**Candidate:** No, the definition changed. Longer gaps now join sessions, so there are fewer and longer ones. Before comparing months I would recompute both with the same limit.

## How do you compute one number per group from a list of rows?
<!-- id: dc-group-mean | related: dc-analyze-table, dc-mean, lc-49 -->

**Task:** Given a list of dictionaries, return the mean of one field for each value of another field.

```python
def average_by(rows, group, field):
    running = {}
    for row in rows:
        entry = running.setdefault(row[group], [0, 0])
        entry[0] += row[field]
        entry[1] += 1
    return {name: total / count for name, (total, count) in running.items()}
```

```pycon
>>> visits = [
...     {"clinic": "north", "wait": 12}, {"clinic": "south", "wait": 30},
...     {"clinic": "north", "wait": 21}, {"clinic": "north", "wait": 6},
... ]
>>> average_by(visits, "clinic", "wait")
{'north': 13.0, 'south': 30.0}
```

**How it works:** One dictionary entry per group stores a sum and a count. `setdefault` creates the entry when a group appears for the first time. One pass over the rows, and memory grows with the number of groups only.

**Edge cases:**
- A row without a value (`None`) breaks the addition. If you skip it, skip it in the count as well.
- No rows give an empty dictionary, not an error.
- A group with one row gets a mean that looks as solid as the others. Return the counts too if people will compare groups.

**Follow-ups:**
- *What is the mean over all visits?* 17.25, from 69 minutes in 4 visits. The mean of the two clinic means is 21.5, which gives the single southern visit as much weight as three northern ones.
- *How would you get a median per group?* Collect the values of each group in a list. A sum and a count do not contain it.
- *And in pandas?* `df.groupby("clinic")["wait"].mean()`. In SQL it is `AVG(wait)` with `GROUP BY clinic`.

**Mock interview:**

**Interviewer:** Average waiting time per clinic, please. Each visit is a dictionary.

**Candidate:** Does every visit have a waiting time?

**Interviewer:** Yes.

**Candidate:** I go through the rows once. For each clinic I keep a sum and a count. At the end I divide. For the four visits I get 13 for north and 30 for south.

**Interviewer:** So south is worse?

**Candidate:** That is one visit. I would show the count beside the average and wait for more data.

**Interviewer:** The visits are in 200 files on several machines.

**Candidate:** Each machine returns its sums and counts per clinic. Those can be added. Averages cannot be averaged, unless each has its count.

**Interviewer:** Now I want the average per clinic and per weekday.

**Candidate:** The key becomes a pair, such as `("north", "Mon")`. The rest stays the same. There are more groups with fewer rows each, so the counts matter even more.

## How do you turn raw predictions into a finding?
<!-- id: dc-analyze-table | related: dc-group-mean, dc-precision-recall-f1, dc-confusion-matrix, ml-precision-recall -->

**Task:** A model looks at leaf photos and says if the plant is sick (1) or healthy (0). Photos come from three kinds of camera. Report the errors per camera and say what they mean.

```python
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
```

```pycon
>>> for line in error_report(LEAF_CHECKS):
...     print(line)
('drone', 5, 0.4, 0, 3)
('phone', 4, 0.75, 1, 0)
('tripod', 3, 1.0, 0, 0)
>>> sum(truth == guess for _, truth, guess in LEAF_CHECKS), len(LEAF_CHECKS)
(8, 12)
>>> sum(truth for _, truth, _ in LEAF_CHECKS)
4
```

**How it works:** Collect the (truth, guess) pairs per camera. A pair (1, 0) is a miss and a pair (0, 1) is a false alarm. Sort by the share of correct answers. The cost is O(n) plus the sort of the few groups.

**What the result says:**
- The model is right on 8 of 12 photos. But only 4 plants are sick, so a model that always says "healthy" is also right on 8 of 12.
- 3 of the 4 errors are false alarms, and all 3 come from the drone. The remaining error is a sick plant that was missed on a phone photo.
- Two problems of a different kind are hidden in one accuracy number. The groups have 3 to 5 photos, so this is a lead to follow, not a proof.

**Edge cases:**
- Print the group size. A share of 1.0 from 3 photos says little.
- `pairs.count` reads the list several times. That is fine for a report, and a `Counter` avoids it for large data.

**Follow-ups:**
- *What would you check next?* The three drone photos. Shadows, blur or height could look like spots on a leaf. Then check how many drone photos the training data had.
- *What would you change first?* It depends on the cost. If a false alarm means an unneeded trip to the field, a higher threshold for drone photos may help at once.
- *How do you report uncertainty?* Add an interval for each share, for example a Wilson interval or a bootstrap over photos.

**Mock interview:**

**Interviewer:** Here are twelve predictions of a plant disease model. Tell me what you see.

**Candidate:** First the base rate. 4 of the 12 plants are sick. The model gets 8 right. Always answering "healthy" also gets 8 right, so accuracy alone does not show any value.

**Interviewer:** So the model is useless?

**Candidate:** No. It finds 3 of the 4 sick plants, and the constant answer finds none. Accuracy hides that. I would look at the kinds of errors and split them by camera.

**Interviewer:** Go on.

**Candidate:** The drone has 2 of 5 right, with 3 false alarms. The phone has 3 of 4 right, with 1 miss. The tripod has 3 of 3 right. So the false alarms come from one source.

**Interviewer:** Would you stop using the drone?

**Candidate:** Not after five photos. I would open those three photos, look for a common cause, and label maybe a hundred more drone photos. If the pattern stays, I would add drone photos to the training data.

**Interviewer:** You have one sentence for the farm manager.

**Candidate:** "The model finds most sick plants, but on drone photos it raises too many false alarms, so please confirm those by eye for now."
