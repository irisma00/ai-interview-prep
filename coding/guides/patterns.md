# Coding patterns

For each pattern: the idea, the signals that point to it, the usual mistakes, reference code, and problems to try.

| Pattern | Wording that points to it |
|---|---|
| [Hashing and counting](#hashing-and-counting) | "seen before", count, group, pairs, frequencies |
| [Two pointers](#two-pointers) | sorted array, pair or triple with a sum, both ends |
| [Read and write pointers](arrays-and-strings.md#read-and-write-pointers) | change a list in place, O(1) extra space |
| [Sliding window](#sliding-window) | longest or shortest contiguous part of an array or string with a condition |
| [Prefix sums](#prefix-sums-and-difference-arrays) | many range sums on fixed data |
| [Prefix sums with a hash map](#prefix-sums-and-difference-arrays) | number of subarrays with sum k |
| [Difference arrays](#prefix-sums-and-difference-arrays) | many range updates, then one read |
| [Binary search](#binary-search) | sorted data, or a yes/no test that switches once |
| [Binary search on the answer](arrays-and-strings.md#binary-search-on-the-answer) | smallest maximum, largest minimum |
| [Monotonic stack](#monotonic-stack) | next greater or smaller element |
| [Monotonic deque](arrays-and-strings.md#monotonic-deque) | maximum in every window |
| [Heap](#heap) | k-th largest, top k, merge k sorted inputs, smallest next item, running median |
| [Intervals](#intervals) | intervals, overlap, merge |
| [Linked lists](#linked-lists) | nodes, reverse, merge, cycle |
| [Graph traversal](#graph-traversal) | connected cells in a grid, reachable, fewest steps |
| [Trees](#trees) | subtree, height, ancestor |
| [Topological sort](#topological-sort) | "must come before" |
| [Weighted shortest path](#weighted-shortest-path) | cheapest route, edges with costs |
| [Union-find](#union-find) | connections arrive over time |
| [Trie](#trie) | prefixes of words |
| [Backtracking](#backtracking) | list all combinations |
| [Dynamic programming](#dynamic-programming) | best value or number of ways, repeated subproblems; subsequence, gaps allowed |
| [Kadane](#dynamic-programming) | largest sum of a contiguous part |
| [Greedy](#greedy) | sort, then always take the best next item |
| [Counting and number systems](#counting-and-number-systems) | "the k-th item" in a regular list |
| [Randomization](#randomization) | shuffle, random pick |
| [Class design](#class-design) | "design a data structure that..." |

## Hashing and counting

**Concept.** A hash map finds a key in O(1) on average, and O(n) in the worst case. Common uses:

- Look up the partner of the current element.
- Count how often each value occurs.
- Group equal things that look different: compute one key that all members of a group share, for example the sorted letters of a word.

**Signals.** Duplicates, pairs with a given property, groups, first or last position of a value.

**Pitfalls.**

- Adding the current element before looking for its partner. It can then match itself.
- Using a list as a key. Keys must not be changeable, so use a tuple.
- Slicing strings in a loop. Each slice copies its characters.

```python
from collections import Counter, defaultdict


def count_equal_pairs(keys):
    """Pairs of positions with the same key. O(n)."""
    seen, pairs = Counter(), 0
    for key in keys:
        pairs += seen[key]  # the current item pairs with every earlier one
        seen[key] += 1
    return pairs


def group_by(items, key):
    groups = defaultdict(list)
    for item in items:
        groups[key(item)].append(item)
    return dict(groups)


same_letters = group_by(["cat", "dog", "act"],
                        key=lambda word: "".join(sorted(word)))
assert list(same_letters.values()) == [["cat", "act"], ["dog"]]
```

**Practice.** [1. Two Sum](https://leetcode.com/problems/two-sum/), [49. Group Anagrams](../arrays-and-hashing/0049-group-anagrams/README.md), [128. Longest Consecutive Sequence](../arrays-and-hashing/0128-longest-consecutive-sequence/README.md), [1512. Number of Good Pairs](https://leetcode.com/problems/number-of-good-pairs/).

## Two pointers

**Concept.** Two positions move through the data, and each step rules out some candidates for good. This needs structure, most often sorted order or symmetry. The pointers start at both ends, or both at the front with one for reading and one for writing. O(n) time and O(1) space. For a pair with a given sum, a hash map also needs O(n) time, but O(n) space.

**Signals.** A sorted array, a palindrome, removing items in place, merging two sorted lists.

**Pitfalls.**

- Using it for pair sums on data that is not sorted.
- Not being able to say why the skipped pairs cannot matter.
- Mixing up `<` and `<=` in the loop.

```python
def pair_with_sum(numbers, target):
    """Positions of two values in a sorted list that add up to target."""
    left, right = 0, len(numbers) - 1
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return left, right
        if total < target:
            # numbers[left] is too small for every remaining partner
            left += 1
        else:
            # numbers[right] is too large for every remaining partner
            right -= 1
    return None


assert pair_with_sum([1, 4, 6, 9], 10) == (0, 3)
assert pair_with_sum([1, 4, 6, 9], 12) is None
```

**Practice.** [125. Valid Palindrome](https://leetcode.com/problems/valid-palindrome/), [11. Container With Most Water](../two-pointers/0011-container-with-most-water/README.md), [15. 3Sum](../two-pointers/0015-3sum/README.md), [88. Merge Sorted Array](../two-pointers/0088-merge-sorted-array/README.md).

## Sliding window

**Concept.** Move the right end forward one step at a time. While the window breaks the rule, move the left end forward. Each end only moves forward, at most n steps in total, so O(n) in spite of the inner loop.

**Signals.** The longest, shortest or number of continuous parts that keep a rule, such as "at most k different letters".

**Pitfalls.**

- It needs a rule that stays true when the window shrinks. Sums with negative numbers do not work this way. Use prefix sums there.
- Not removing a key when its count reaches 0.
- For "exactly k", count "at most k" minus "at most k - 1".

```python
def longest_with_k_distinct(text, k):
    """Length of the longest part of text with at most k different
    characters."""
    count, left, best = Counter(), 0, 0
    for right, ch in enumerate(text):
        count[ch] += 1
        while len(count) > k:
            count[text[left]] -= 1
            if count[text[left]] == 0:
                del count[text[left]]
            left += 1
        best = max(best, right - left + 1)
    return best


assert longest_with_k_distinct("aabacca", 2) == 4
```

A window of fixed size is in [Arrays and strings](arrays-and-strings.md#sliding-window).

**Practice.** [3. Longest Substring Without Repeating Characters](../sliding-window/0003-longest-substring-without-repeating/README.md), [424. Longest Repeating Character Replacement](../sliding-window/0424-character-replacement/README.md), [76. Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/), [713. Subarray Product Less Than K](../sliding-window/0713-product-less-than-k/README.md).

## Prefix sums and difference arrays

**Concept.** `prefix[i]` is the sum of the first i items. The sum of any range is then the difference of two entries, in O(1): from i to j, both included, it is `prefix[j + 1] - prefix[i]`.

With a hash map, prefix sums count the subarrays with sum k. A subarray that ends here has sum k if an earlier prefix equals the current one minus k. O(n) time and space. It works with negative numbers, where a sliding window does not.

A difference array is the reverse. To add a value to a whole range, record only the two borders. One running sum at the end gives the final values. O(n + number of updates), instead of O(n) for every update.

**Signals.** Many range sums. The number of subarrays with a given sum. Many updates to ranges, read only at the end.

**Pitfalls.**

- Forgetting the empty prefix with sum 0.
- Being off by one at the right end.
- In two dimensions, subtracting the corner twice without adding it back.

```python
def build_prefix(numbers):
    prefix = [0]
    for x in numbers:
        prefix.append(prefix[-1] + x)
    return prefix


prefix = build_prefix([3, 1, 4, 1])
assert prefix == [0, 3, 4, 8, 9]
assert prefix[3] - prefix[1] == 5  # 1 + 4


def subarrays_with_sum(numbers, k):
    """Works with negative numbers too."""
    seen = Counter({0: 1})  # the empty prefix
    running = result = 0
    for x in numbers:
        running += x
        result += seen[running - k]
        seen[running] += 1
    return result


assert subarrays_with_sum([2, -1, 1, 2], 2) == 4


class RectangleSums:
    def __init__(self, grid):
        rows, cols = len(grid), len(grid[0])
        self.prefix = [[0] * (cols + 1) for _ in range(rows + 1)]
        for r in range(rows):
            for c in range(cols):
                self.prefix[r + 1][c + 1] = (
                    grid[r][c] + self.prefix[r][c + 1]
                    + self.prefix[r + 1][c] - self.prefix[r][c])

    def total(self, top, left, bottom, right):
        """Sum of the rectangle, both corners included."""
        p = self.prefix
        return (p[bottom + 1][right + 1] - p[top][right + 1]
                - p[bottom + 1][left] + p[top][left])


def apply_range_updates(n, updates):
    """Each update (left, right, value) adds value to the positions
    left..right."""
    change = [0] * (n + 1)
    for left, right, value in updates:  # right is included
        change[left] += value
        change[right + 1] -= value
    result, running = [], 0
    for i in range(n):
        running += change[i]
        result.append(running)
    return result


assert apply_range_updates(5, [(0, 2, 1), (1, 4, 2)]) == [1, 3, 3, 2, 2]
```

**Practice.** [560. Subarray Sum Equals K](../prefix-sums/0560-subarray-sum-equals-k/README.md), [525. Contiguous Array](../prefix-sums/0525-contiguous-array/README.md), [304. Range Sum Query 2D](https://leetcode.com/problems/range-sum-query-2d-immutable/), [1109. Corporate Flight Bookings](https://leetcode.com/problems/corporate-flight-bookings/).

## Binary search

**Concept.** It works on any test that switches once, from false to true. A sorted array is one case. Another is searching the answer: if a value x is enough, every larger value is enough too, so find the smallest x that works. The cost is O(log(range)) times the cost of one test.

**Signals.** Sorted input. "The smallest capacity that...", "the last day on which...".

**Pitfalls.**

- A loop that never ends. With `low = middle`, round the middle up. With `high = middle`, round it down.
- A test that switches more than once.
- `bisect_left` gives the first position with a value of at least x. `bisect_right` gives the first position with a value above x.

```python
def lower_bound(numbers, target):
    """First position with a value of at least target, or the length.
    The same as bisect_left."""
    low, high = 0, len(numbers)
    while low < high:
        middle = (low + high) // 2
        if numbers[middle] < target:
            low = middle + 1
        else:
            high = middle
    return low


assert lower_bound([1, 3, 3, 8], 3) == 1
assert lower_bound([1, 3, 3, 8], 9) == 4


def first_true(low, high, works):
    """Smallest x in [low, high] with works(x). works(high) must be True."""
    while low < high:
        middle = (low + high) // 2
        if works(middle):
            high = middle
        else:
            low = middle + 1
    return low


def last_true(low, high, works):
    """Largest x in [low, high] with works(x). works(low) must be True."""
    while low < high:
        middle = (low + high + 1) // 2
        if works(middle):
            low = middle
        else:
            high = middle - 1
    return low
```

Code for [searching the answer](arrays-and-strings.md#binary-search-on-the-answer) and for a [rotated sorted list](arrays-and-strings.md#rotated-sorted-list) is in Arrays and strings.

**Practice.** [35. Search Insert Position](../binary-search/0035-search-insert-position/README.md), [875. Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/), [1011. Capacity to Ship Packages](https://leetcode.com/problems/capacity-to-ship-packages-within-d-days/), [410. Split Array Largest Sum](../binary-search/0410-split-array-largest-sum/README.md), [1970. Last Day Where You Can Still Cross](../graphs/1970-last-day-to-cross/README.md).

## Monotonic stack

**Concept.** Keep a stack whose values only fall, or only rise. When a new value breaks the order, the removed items have just met their next greater or smaller value. Each position is added once and removed at most once, so O(n) in spite of the nested loop.

**Signals.** The next greater or smaller element, how far a value can "see", the largest rectangle under bars.

**Pitfalls.**

- Storing values when positions are needed for distances.
- Choosing the wrong comparison for equal values.
- Forgetting the items that are still on the stack at the end.

```python
def next_greater(numbers):
    """For each item, the next larger value to its right, or -1."""
    result, stack = [-1] * len(numbers), []
    for i, x in enumerate(numbers):
        while stack and numbers[stack[-1]] < x:
            result[stack.pop()] = x
        stack.append(i)
    return result


def days_until_warmer(temperatures):
    """For each day, the number of days until a warmer one, or 0."""
    answer = [0] * len(temperatures)
    # positions that still wait for a larger value,
    # their temperatures never increase
    waiting = []
    for i, value in enumerate(temperatures):
        while waiting and temperatures[waiting[-1]] < value:
            j = waiting.pop()
            answer[j] = i - j
        waiting.append(i)
    return answer


assert days_until_warmer([20, 18, 19, 25]) == [3, 1, 1, 0]


def largest_rectangle(heights):
    """Largest rectangle that fits under a row of bars of width 1."""
    stack, best = [], 0  # (first position this height reaches back to, height)
    # the 0 empties the stack at the end
    for i, height in enumerate(heights + [0]):
        start = i
        while stack and stack[-1][1] >= height:
            start, taller = stack.pop()
            best = max(best, taller * (i - start))
        stack.append((start, height))
    return best
```

**Practice.** [739. Daily Temperatures](https://leetcode.com/problems/daily-temperatures/), [496. Next Greater Element I](https://leetcode.com/problems/next-greater-element-i/), [84. Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/), [42. Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/).

## Heap

**Concept.** `heapq` is a min-heap on a list. Add and remove cost O(log n), reading the smallest item `heap[0]` costs O(1), and `heapify` costs O(n). For a max-heap, store negative keys.

- *Top k:* keep a min-heap of size k. O(n log k).
- *Running median:* a max-heap for the lower half and a min-heap for the upper half.
- *Keys that change:* add a new entry and skip old ones when they come to the top.

**Signals.** The k largest or closest items, merging sorted lists, always taking the smallest next item.

**Pitfalls.**

- Expecting the list to be sorted. Only the first item is guaranteed.
- Tuples with equal keys compare the next field. Add a counter if that field cannot be compared.

```python
import heapq


def k_largest(numbers, k):
    heap = []
    for x in numbers:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(heap, reverse=True)
```

Two heaps, one for each half of the values, give the median of a stream: [code](../../data-coding/streaming.md).

**Practice.** [215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/), [347. Top K Frequent Elements](../arrays-and-hashing/0347-top-k-frequent/README.md), [23. Merge k Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/), [295. Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/).

## Intervals

**Concept.** Sorting puts related elements next to each other. Sort by start, and only the last merged interval can overlap the next one. O(n log n) time. If intervals keep arriving, hold them in a sorted list and find the place with `bisect`. The search is O(log n), but inserting into a Python list is O(n).

**Signals.** Meetings, bookings, ranges that overlap or have gaps.

**Pitfalls.**

- Not asking whether `[1, 3]` and `[3, 5]` overlap.
- Taking the end of the later interval instead of the larger end. One interval can lie inside another.
- To keep as many intervals as possible, sort by end, not by start.

```python
def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            # max, because one interval can lie inside another
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


assert merge_intervals([[5, 8], [1, 3], [2, 4]]) == [[1, 4], [5, 8]]
assert merge_intervals([[1, 9], [2, 3]]) == [[1, 9]]


def most_overlapping(intervals):
    """Largest number of intervals open at once. An interval that ends at t
    frees its place at t, so intervals that only touch do not overlap."""
    events = sorted([(start, 1) for start, _ in intervals]
                    + [(end, -1) for _, end in intervals])
    current = best = 0
    for _, change in events:  # at equal times, -1 sorts before 1
        current += change
        best = max(best, current)
    return best


assert most_overlapping([(1, 4), (2, 5), (4, 6)]) == 2
```

**Practice.** [56. Merge Intervals](https://leetcode.com/problems/merge-intervals/), [57. Insert Interval](https://leetcode.com/problems/insert-interval/), [435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/), [729. My Calendar I](https://leetcode.com/problems/my-calendar-i/).

## Linked lists

**Concept.** Three tools solve most problems: a dummy node in front of the head, a slow and a fast pointer, and reversing links in place.

**Signals.** The middle of a list, a cycle, merging, removing a node.

**Pitfalls.**

- Losing the rest of the list by changing `next` too early.
- Special code for the head. A dummy node removes it.
- Reading `node.next` when `node` is `None`.

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def reverse_list(head):
    previous = None
    while head:
        following = head.next
        head.next = previous
        previous, head = head, following
    return previous


def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False
```

**Practice.** [2. Add Two Numbers](../linked-list/0002-add-two-numbers/README.md), [206. Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/), [21. Merge Two Sorted Lists](https://leetcode.com/problems/merge-two-sorted-lists/), [141. Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/).

## Graph traversal

**Concept.** BFS visits level by level and finds the fewest steps. DFS goes deep and suits groups, cycles and full searches. Both take O(V + E). Details and code: [DFS and BFS](dfs-and-bfs.md).

**Signals.** A grid with neighbors, connected parts, reachability, spreading, the fewest moves between states.

**Pitfalls.**

- Marking a node on removal instead of on adding.
- Forgetting that the graph can have several parts.
- Deep recursion in Python.

```python
from collections import deque


def fewest_steps(grid, start, target):
    """Steps between two cells, moving over 0 and not over 1. Returns -1 if
    there is no way."""
    rows, cols = len(grid), len(grid[0])
    if grid[start[0]][start[1]] == 1:
        return -1
    steps, queue = {start: 0}, deque([start])
    while queue:
        cell = queue.popleft()
        if cell == target:
            return steps[cell]
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            r, c = cell[0] + dr, cell[1] + dc
            if (0 <= r < rows and 0 <= c < cols
                    and grid[r][c] == 0 and (r, c) not in steps):
                steps[r, c] = steps[cell] + 1
                queue.append((r, c))
    return -1
```

**Practice.** [200. Number of Islands](../graphs/0200-number-of-islands/README.md), [994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/), [133. Clone Graph](https://leetcode.com/problems/clone-graph/), [752. Open the Lock](https://leetcode.com/problems/open-the-lock/).

## Trees

**Concept.** Decide what `f(node)` returns to its parent: a number, a flag, or a pair. Combine the results of the children. If the final answer is something else, record it on the side. O(n) time, O(h) space for height h.

**Signals.** Heights, sums, ancestors, choices where a node depends on its children.

**Pitfalls.**

- Comparing values where the nodes themselves matter.
- Checking a rule only between parent and child, when it covers the whole subtree.
- Very deep trees and Python's recursion limit.

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def lowest_common_ancestor(root, p, q):
    """p and q are nodes of the tree."""
    if root is None or root is p or root is q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    return root if left and right else left or right


def best_sum_without_neighbors(root):
    """Largest sum of nodes when a node and its parent cannot both be
    chosen."""
    def solve(node):  # returns (best with this node, best without it)
        if node is None:
            return 0, 0
        left, right = solve(node.left), solve(node.right)
        return node.val + left[1] + right[1], max(left) + max(right)

    return max(solve(root))
```

**Practice.** [104. Maximum Depth](../trees/0104-maximum-depth-of-binary-tree/README.md), [98. Validate Binary Search Tree](../trees/0098-validate-binary-search-tree/README.md), [236. Lowest Common Ancestor](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/), [173. Binary Search Tree Iterator](https://leetcode.com/problems/binary-search-tree-iterator/), [337. House Robber III](https://leetcode.com/problems/house-robber-iii/).

## Topological sort

**Concept.** Order the nodes of a directed graph so that every edge points forward. Kahn's algorithm keeps taking nodes that no remaining node points to. If some nodes are never taken, there is a cycle. O(V + E).

**Signals.** Prerequisites, build steps, "x must come before y".

**Pitfalls.**

- Turning the edges around.
- Not checking that all nodes were taken.
- The order is unique only if there is never a choice between two nodes.

```python
def topological_sort(n, edges):
    """Returns (order, is_unique). The order is None if there is a cycle."""
    following, incoming = [[] for _ in range(n)], [0] * n
    for before, after in edges:
        following[before].append(after)
        incoming[after] += 1
    queue = deque(i for i in range(n) if incoming[i] == 0)
    order, unique = [], True
    while queue:
        if len(queue) > 1:
            unique = False
        node = queue.popleft()
        order.append(node)
        for after in following[node]:
            incoming[after] -= 1
            if incoming[after] == 0:
                queue.append(after)
    return (order, unique) if len(order) == n else (None, False)
```

**Practice.** [207. Course Schedule](../graphs/0207-course-schedule/README.md), [210. Course Schedule II](https://leetcode.com/problems/course-schedule-ii/), [802. Find Eventual Safe States](https://leetcode.com/problems/find-eventual-safe-states/), [2115. Find All Possible Recipes](https://leetcode.com/problems/find-all-possible-recipes-from-given-supplies/).

## Weighted shortest path

**Concept.**

| Edge costs | Algorithm | Time |
|---|---|---|
| All equal | BFS | O(V + E) |
| 0 or 1 | BFS with a deque, cost 0 goes to the front | O(V + E) |
| Zero or more | Dijkstra | O((V + E) log V) |
| Negative possible | Bellman-Ford | O(V E) |
| All pairs, small V | Floyd-Warshall | O(V^3) |

Dijkstra also works when the cost of a path is its largest edge instead of the sum.

**Signals.** Travel times, "the fewest special cells", BFS problems where steps get a cost.

**Pitfalls.**

- Dijkstra with negative costs.
- Not skipping old heap entries.
- Stopping when the target is added instead of when it is removed.

```python
def dijkstra(n, edges_from, start):
    """edges_from[u] is a list of (v, cost) with cost >= 0."""
    distance = [float("inf")] * n
    distance[start] = 0
    heap = [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > distance[u]:
            continue  # an old entry
        for v, cost in edges_from[u]:
            if d + cost < distance[v]:
                distance[v] = d + cost
                heapq.heappush(heap, (distance[v], v))
    return distance


def zero_one_bfs(n, edges_from, start):
    """The same result when every cost is 0 or 1."""
    distance = [float("inf")] * n
    distance[start] = 0
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v, cost in edges_from[u]:
            if distance[u] + cost < distance[v]:
                distance[v] = distance[u] + cost
                if cost == 0:
                    queue.appendleft(v)
                else:
                    queue.append(v)
    return distance
```

**Practice.** [743. Network Delay Time](../graphs/0743-network-delay-time/README.md), [778. Swim in Rising Water](../graphs/0778-swim-in-rising-water/README.md), [1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/), [787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/).

## Union-find

**Concept.** Each group has one representative. `find` returns it and `union` joins two groups. With shorter paths in `find` and joining the smaller group to the larger one, each step is almost constant.

**Signals.** Connections that arrive one at a time, the number of groups after each step, the edge that closes a cycle in an undirected graph.

**Pitfalls.**

- It cannot remove connections. If all events are known in advance, go backward in time.
- It does not find cycles in directed graphs.
- Comparing `parent[a]` and `parent[b]` instead of `find(a)` and `find(b)`.

```python
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.groups = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        """Returns False if a and b were already connected."""
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        self.groups -= 1
        return True
```

**Practice.** [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/), [684. Redundant Connection](https://leetcode.com/problems/redundant-connection/), [721. Accounts Merge](https://leetcode.com/problems/accounts-merge/), [1970. Last Day Where You Can Still Cross](../graphs/1970-last-day-to-cross/README.md).

## Trie

**Concept.** A tree of letters. Each path from the root spells a prefix. Adding or finding a word of length L takes O(L), no matter how many words are stored.

**Signals.** Prefix questions, suggestions while typing, many words searched at once in a grid.

**Pitfalls.**

- No mark for the end of a word. A prefix then looks like a word.
- Using a trie for exact lookups only. A hash set is simpler.

```python
class Trie:
    def __init__(self):
        self.children = {}
        self.passing = 0  # words that go through this node
        self.is_word = False

    def insert(self, word):
        node = self
        for ch in word:
            node = node.children.setdefault(ch, Trie())
            node.passing += 1
        node.is_word = True

    def _walk(self, text):
        node = self
        for ch in text:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def contains(self, word):
        node = self._walk(word)
        return node is not None and node.is_word

    def count_prefix(self, prefix):
        """Number of inserted words that start with a non-empty prefix."""
        node = self._walk(prefix)
        return node.passing if node else 0
```

**Practice.** [208. Implement Trie](https://leetcode.com/problems/implement-trie-prefix-tree/), [211. Design Add and Search Words](https://leetcode.com/problems/design-add-and-search-words-data-structure/), [212. Word Search II](https://leetcode.com/problems/word-search-ii/), [648. Replace Words](https://leetcode.com/problems/replace-words/).

## Backtracking

**Concept.** Choose, explore, undo. It walks a tree of choices and keeps only the current path. The time is about the number of leaves times the work per leaf, so it is exponential in general.

**Signals.** "Return all...", small limits such as n up to 20, puzzles with rules.

**Pitfalls.**

- Storing the path itself instead of a copy.
- Not undoing a change.
- Checking the rules only at the end. Checking after each choice cuts whole branches.

```python
def combinations_with_sum(numbers, target):
    """All ways to reach target. Different positive numbers, each may be used
    many times."""
    numbers, result, path = sorted(numbers), [], []

    def backtrack(start, remaining):
        if remaining == 0:
            result.append(path[:])
            return
        for i in range(start, len(numbers)):
            if numbers[i] > remaining:
                break  # sorted, so all later numbers are too large as well
            path.append(numbers[i])
            backtrack(i, remaining - numbers[i])
            path.pop()

    backtrack(0, target)
    return result
```

**Practice.** [17. Letter Combinations](../backtracking/0017-letter-combinations/README.md), [78. Subsets](https://leetcode.com/problems/subsets/), [46. Permutations](https://leetcode.com/problems/permutations/), [39. Combination Sum](https://leetcode.com/problems/combination-sum/), [51. N-Queens](https://leetcode.com/problems/n-queens/).

## Dynamic programming

**Concept.** Name four things: the state, the step from smaller states, the start values, and the order. The time is the number of states times the work per state. A common way there: plain recursion, then a cache, then a table, then only the last few values.

**Signals.** The number of ways, the smallest cost, take or skip, and subproblems that repeat.

**Pitfalls.**

- A state that leaves out something the future depends on.
- Wrong start values. Use infinity for "not possible", not 0.
- Updating a value in place while the old one is still needed.

```python
import bisect


def max_subarray(numbers):
    """Kadane: largest sum of a non-empty contiguous part. O(n) time.
    The state is the best sum that ends here."""
    # start with the first element, not with 0:
    # otherwise a list with only negative numbers gives 0
    best = ending_here = numbers[0]
    for x in numbers[1:]:
        # extend the previous part, or start again if its sum is negative
        ending_here = max(x, ending_here + x)
        best = max(best, ending_here)
    return best


assert max_subarray([2, -5, 3, 4, -1]) == 7
assert max_subarray([-3, -1, -2]) == -1


def fewest_coins(coins, amount):
    """best[a] is the smallest number of coins that add up to a."""
    best = [0] + [float("inf")] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                best[a] = min(best[a], best[a - coin] + 1)
    return best[amount] if best[amount] != float("inf") else -1


def longest_increasing_subsequence(numbers):
    """O(n log n). tails[k] is the smallest last value of an increasing
    subsequence of length k + 1."""
    tails = []
    for x in numbers:
        i = bisect.bisect_left(tails, x)
        tails[i:i + 1] = [x]  # replaces an entry or adds one at the end
    return len(tails)
```

**Practice.** [70. Climbing Stairs](https://leetcode.com/problems/climbing-stairs/), [53. Maximum Subarray](../greedy-and-dp/0053-maximum-subarray/README.md), [322. Coin Change](https://leetcode.com/problems/coin-change/), [300. Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/), [1143. Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/).

## Greedy

**Concept.** Take the best choice now and never go back, often after sorting. It needs a proof. The usual one is an exchange argument: any best solution can be changed to include the greedy choice without getting worse. Another is to show an upper limit and then reach it.

**Signals.** Choosing as many items as possible, the fewest jumps, a simple rule that survives small tests.

**Pitfalls.**

- Trusting the rule without a proof or a test against brute force. With the coins 1, 3 and 4 and the amount 6, taking the largest coin first gives 3 coins. The best is 3 + 3.
- A choice that limits later choices, such as a fee or a waiting time. That usually needs dynamic programming.

```python
def most_non_overlapping(intervals):
    """Keep as many intervals as possible: always take the one that ends
    first."""
    count, last_end = 0, float("-inf")
    for start, end in sorted(intervals, key=lambda interval: interval[1]):
        if start >= last_end:
            count += 1
            last_end = end
    return count
```

**Practice.** [122. Best Time to Buy and Sell Stock II](../greedy-and-dp/0122-buy-and-sell-stock-ii/README.md), [45. Jump Game II](https://leetcode.com/problems/jump-game-ii/), [435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/), [621. Task Scheduler](https://leetcode.com/problems/task-scheduler/).

## Counting and number systems

**Concept.** If a list is regular, compute the k-th item directly. Skip whole blocks of known size until k falls into one, then decode the rest. If each position has its own number of options, treat k as a number with a different base per position.

**Signals.** "The k-th..." with a k far too large to list everything.

**Pitfalls.**

- Mixing counts from 0 and from 1.
- Listing everything when the limits forbid it. When the search space is small, listing is fine: state its size.

```python
def kth_digit(k):
    """The k-th digit, counted from 1, of 123456789101112..."""
    length, count, first = 1, 9, 1
    while k > length * count:  # skip all numbers with this many digits
        k -= length * count
        length, count, first = length + 1, count * 10, first * 10
    number = first + (k - 1) // length
    return int(str(number)[(k - 1) % length])
```

**Practice.** [400. Nth Digit](https://leetcode.com/problems/nth-digit/), [60. Permutation Sequence](https://leetcode.com/problems/permutation-sequence/), [168. Excel Sheet Column Title](https://leetcode.com/problems/excel-sheet-column-title/).

## Randomization

**Concept.** For a fair shuffle, go from the last position to the first and swap each item with a random one at or before it. All n! orders are then equally likely. For a pick with weights, build prefix sums and binary search a random number.

**Signals.** Shuffle, sample, pick by weight.

**Pitfalls.**

- Swapping with any position in the whole list. For n = 3 there are 27 equally likely runs but 6 orders. 27 is not divisible by 6, so the result cannot be fair.
- Off-by-one errors in the random range. `random.randint` includes both ends.

```python
import random


def shuffle(items):
    for i in range(len(items) - 1, 0, -1):
        j = random.randint(0, i)
        items[i], items[j] = items[j], items[i]
    return items


class WeightedPicker:
    """Returns position i with a chance of weights[i] / sum(weights). Weights
    are positive integers."""

    def __init__(self, weights):
        self.prefix, total = [], 0
        for weight in weights:
            total += weight
            self.prefix.append(total)

    def pick(self):
        pick = random.randint(1, self.prefix[-1])
        return bisect.bisect_left(self.prefix, pick)
```

**Practice.** [384. Shuffle an Array](https://leetcode.com/problems/shuffle-an-array/), [528. Random Pick with Weight](https://leetcode.com/problems/random-pick-with-weight/), [380. Insert Delete GetRandom O(1)](https://leetcode.com/problems/insert-delete-getrandom-o1/), [398. Random Pick Index](https://leetcode.com/problems/random-pick-index/).

## Class design

**Concept.** Write the methods first, with the cost each one should have. Then choose the data structures that reach those costs. State the rule that must hold between calls, for example "the list and the map describe the same items".

**Signals.** "Design a class that supports...", several operations with required costs.

**Pitfalls.**

- Two structures that get out of step after a removal.
- No answer for empty states and repeated items.
- Adding features that nobody asked for.

Example: a cache that drops the item that was not used for the longest time. An `OrderedDict` keeps the items in order of use, so both methods are O(1).

```python
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.items = OrderedDict()  # oldest use first

    def get(self, key):
        if key not in self.items:
            return None
        self.items.move_to_end(key)
        return self.items[key]

    def put(self, key, value):
        self.items[key] = value
        self.items.move_to_end(key)
        if len(self.items) > self.capacity:
            self.items.popitem(last=False)
```

**Practice.** [146. LRU Cache](https://leetcode.com/problems/lru-cache/), [155. Min Stack](https://leetcode.com/problems/min-stack/), [362. Design Hit Counter](https://leetcode.com/problems/design-hit-counter/), [981. Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/).
