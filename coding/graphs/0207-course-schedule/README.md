# 207. Course Schedule
<!-- id: lc-207 | difficulty: Medium | related: lc-200, lc-743 -->

## Problem

There are V courses, numbered from 0, and E pairs. The pair `[a, b]` means that course b must be taken before course a. Decide whether all courses can be finished. V is at most 2,000 and E at most 5,000. [Full problem on LeetCode](https://leetcode.com/problems/course-schedule/).

Example: with 5 courses and the pairs `[1,4], [2,4], [0,1], [0,2]` the answer is true. One order is 3, 4, 1, 2, 0. If the pair `[4,0]` is added, the answer is false.

Code: [course_schedule.py](course_schedule.py)

## Ask first

| Question | Why it matters |
|---|---|
| Does `[a, b]` mean b comes first? | It sets the direction of the edges. |
| Only true or false, or also the order? | The order is a common follow-up. |
| Do courses without any pair count? | Yes. The code must loop over all courses, not only those in pairs. |
| Can a pair be `[3, 3]`? | Then the answer is false. Both solutions handle it without a special case. |
| How many courses and pairs? | The graph is sparse, so use lists of neighbors. A chain of 2,000 is too deep for recursion with Python's default limit. |

## Key idea

Draw an edge from each prerequisite to the course that needs it. All courses can be finished exactly when this directed graph has no cycle. On a cycle, every course waits for another one, so none can start first.

## Approaches

| Approach | Function | Time | Space |
|---|---|---|---|
| Scan all courses again and again, take what is possible | not in the file | O(V (V + E)) | O(V + E) |
| DFS with three states | `can_finish` | O(V + E) | O(V + E) |
| Kahn's algorithm | `can_finish_kahn` | O(V + E) | O(V + E) |

**From scanning to Kahn.** The scan checks the same courses many times. But a course becomes available at one moment only: when its last open prerequisite is taken. Kahn's algorithm counts the open prerequisites of each course and puts the course in a queue when its count reaches 0.

**Why Kahn is correct.**

- *There is a cycle.* Look at the first course of the cycle that would be taken. The course before it on the cycle would have to be taken even earlier. That is a contradiction, so no course on the cycle is taken, and `taken < num_courses`.
- *There is no cycle.* The courses that are left never form a cycle either. So one of them has no open prerequisite: otherwise one could walk backward forever, and with finitely many courses that means a cycle. So the queue does not run empty before all courses are taken.

**Why DFS needs three states.** A course can be reached twice without a cycle. In the example, course 0 is needed by 1 and by 2. A single "visited" mark would report a cycle there. A cycle exists only if DFS meets a course that is still in progress.

| State | Meaning | Met again |
|---|---|---|
| `NEW` | not visited yet | visit it |
| `IN_PROGRESS` | on the current path | cycle |
| `DONE` | finished, no cycle behind it | skip it |

## Pitfalls

- One visited set for DFS in a directed graph. A shared prerequisite then looks like a cycle.
- Using union-find. It finds cycles in undirected graphs only.
- Starting only from course 0. A cycle can sit in another part of the graph.
- Forgetting the `DONE` state. Shared prerequisites are then explored again and again, which can take exponential time.
- Recursion depth. `can_finish` uses two Python frames per course, one for `dfs` and one for the generator inside `all`. With the default limit of 1000, a chain of about 500 courses already fails. Use `can_finish_kahn` or raise the limit.
- `[[]] * n` for the neighbor lists. All entries are the same list.

## Follow-ups

**How many semesters are needed if there is no limit per semester?** Process the queue level by level, as in BFS, and count the levels. This equals the number of courses on the longest chain.

**Return the smallest order in dictionary order.** Replace the queue with a min-heap. O((V + E) log V).

**Answer many questions of the form "is x needed before y"?** For a small V, compute all reachable pairs once, for example with Floyd-Warshall in O(V^3). Each question is then O(1).

## Mock interview

**Interviewer:** There are n courses, numbered from 0 to n - 1. You also get pairs `[a, b]`, which mean that b must be taken before a. Can all courses be finished?

**Candidate:** I model it as a directed graph. Each course is a node, and each pair is an edge from b to a. A valid order exists exactly when the graph has no directed cycle, because every course on a cycle waits for another one on the same cycle. Do you want only true or false, or the order as well?

**Interviewer:** True or false for now.

**Candidate:** Courses that appear in no pair can be taken at any time, and they still count?

**Interviewer:** Yes.

**Candidate:** Can a pair name the same course twice, like `[3, 3]`?

**Interviewer:** What would you return?

**Candidate:** False, since a course cannot come before itself. Are the pairs unique and the numbers in range?

**Interviewer:** Yes to both. There are up to 2,000 courses and 5,000 pairs.

**Candidate:** So the graph is sparse: 5,000 edges out of about 4 million possible ones. I will use lists of neighbors and aim for O(V + E). One note about Python: a chain can be 2,000 courses long, and the default recursion limit is 1000. I will keep that in mind.

**Interviewer:** What is the simplest solution?

**Candidate:** Simulate it. Scan all courses and take each one whose prerequisites are all taken. Repeat until a full scan takes nothing new. Then check whether every course was taken. One scan costs O(V + E). In the worst case each scan takes only one course, for example a chain that is listed in the wrong direction. So it is O(V (V + E)), about 14 million steps here.

**Interviewer:** That might even pass. Can you do better?

**Candidate:** Yes. Most of that work checks courses again when nothing has changed. A course becomes available only when its last open prerequisite is taken. So I count the open prerequisites of each course. All courses with count 0 go into a queue. When I take a course, I lower the count of every course it unlocks. When a count reaches 0, that course joins the queue. At the end I compare the number of taken courses with n. This is Kahn's algorithm.

**Interviewer:** Code it.

**Candidate:**

```python
def can_finish_kahn(num_courses, prerequisites):
    unlocks = [[] for _ in range(num_courses)]
    open_needs = [0] * num_courses
    for course, prerequisite in prerequisites:
        unlocks[prerequisite].append(course)
        open_needs[course] += 1

    queue = deque(c for c in range(num_courses) if open_needs[c] == 0)
    taken = 0
    while queue:
        taken += 1
        for course in unlocks[queue.popleft()]:
            open_needs[course] -= 1
            if open_needs[course] == 0:
                queue.append(course)
    return taken == num_courses
```

`unlocks[b]` lists the courses that need b. `open_needs[a]` is the number of prerequisites of a that are not taken yet.

**Interviewer:** Try it on an example with a cycle.

**Candidate:** Four courses with the pairs `[1,0], [2,1], [3,2], [1,3]`. The edges are 0 to 1, 1 to 2, 2 to 3, and 3 to 1.

| Step | Queue | Taken | open_needs of 0, 1, 2, 3 |
|---|---|---|---|
| start | [0] | 0 | 0, 2, 1, 1 |
| take 0 | [] | 1 | 0, 1, 1, 1 |

The queue is empty and 1 is not 4, so the answer is false. The courses 1, 2 and 3 are left, and they form the cycle. For a pair `[0,0]`, the count of course 0 starts at 1 and never drops, so that is false as well.

**Interviewer:** Why does taking all n courses prove that there is no cycle, and the other way around?

**Candidate:** Suppose there is a cycle. For the first course on it to be taken, the course before it on the cycle must be taken earlier, which contradicts "first". So no course on a cycle is ever taken, and the count stays below n. Now suppose there is no cycle. Among the courses that are left, one has no open prerequisite. If each had one, I could walk backward forever, and I would have to repeat a course, which is a cycle. So the queue never runs empty too early, and all n are taken.

**Interviewer:** Complexity?

**Candidate:** O(V + E) time. Each course enters and leaves the queue once, and each pair is used twice: once to build the lists and once to lower a count. The lists take O(V + E) space, and the counts and the queue take O(V).

**Interviewer:** Could you use DFS instead?

**Candidate:** Yes. From each course I follow its prerequisites. If I come back to a course that is on the current path, there is a cycle.

**Interviewer:** Is one visited set enough for that?

**Candidate:** No. Say course 3 needs 1 and 2, and both need 0. DFS goes 3, 1, 0, finishes 0 and 1, then goes to 2 and meets 0 again. Course 0 was visited, but it is not on the current path. It is a shared prerequisite, not a cycle. So I use three states: new, in progress and done. Only "in progress" means a cycle.

```python
def can_finish(num_courses, prerequisites):
    needs = [[] for _ in range(num_courses)]
    for course, prerequisite in prerequisites:
        needs[course].append(prerequisite)

    NEW, IN_PROGRESS, DONE = 0, 1, 2
    state = [NEW] * num_courses

    def dfs(course):
        if state[course] != NEW:
            return state[course] == DONE
        state[course] = IN_PROGRESS
        if not all(dfs(prerequisite) for prerequisite in needs[course]):
            return False
        state[course] = DONE
        return True

    return all(dfs(course) for course in range(num_courses))
```

**Interviewer:** What does the done state give you besides correctness?

**Candidate:** Speed. Each course is explored once. Without it, shared prerequisites would be explored again on every path, which can grow exponentially.

**Interviewer:** Any problem with this version in Python?

**Candidate:** The depth. On a chain, each course adds two frames, one for `dfs` and one for the generator inside `all`. A chain of about 500 courses reaches the default limit. I would use Kahn's algorithm, or raise the limit.

**Interviewer:** Which tests would you run?

**Candidate:** One course and no pairs gives true. A pair `[0,0]` gives false. Two courses that need each other give false. Four courses with `[1,0], [3,2], [2,3]` give false, and the cycle is not reachable from course 0. The shared prerequisite case gives true. Chains of 2,000 courses in both directions check the depth, because only one direction is deep for DFS.

**Interviewer:** Now I want the order itself.

**Candidate:** With Kahn's algorithm I store each course when I take it, and return the list if it has n entries. This is [LeetCode 210](https://leetcode.com/problems/course-schedule-ii/).

```python
def find_order(num_courses, prerequisites):
    unlocks = [[] for _ in range(num_courses)]
    open_needs = [0] * num_courses
    for course, prerequisite in prerequisites:
        unlocks[prerequisite].append(course)
        open_needs[course] += 1
    order = [c for c in range(num_courses) if open_needs[c] == 0]
    # the list grows while it is read, so it acts as the queue
    for taken in order:
        for course in unlocks[taken]:
            open_needs[course] -= 1
            if open_needs[course] == 0:
                order.append(course)
    return order if len(order) == num_courses else []
```

With DFS I add a course to the list when it is done. My DFS follows edges from a course to its prerequisites, so everything it needs is already in the list, and I do not have to reverse it. If the edges pointed the other way, I would reverse the list.

**Interviewer:** Is the order unique?

**Candidate:** Usually not. If 1 and 2 both need only 0, then 0, 1, 2 and 0, 2, 1 are both valid. It is unique only if the queue never holds more than one course.

**Interviewer:** Last question. The pairs arrive one at a time. I want the first pair that makes the plan impossible.

**Candidate:** A direct way: before adding the edge from b to a, check whether a already reaches b. That is one search per pair, so O(E (V + E)), about 35 million steps here. It is faster to use the fact that a cycle never goes away when pairs are added. So "the first k pairs contain a cycle" is false up to some k and true from then on. I binary search for that k and run Kahn on the first k pairs. That is about 13 runs, O((V + E) log E). If the pairs come in live, there are algorithms that keep an order up to date after each new edge.
