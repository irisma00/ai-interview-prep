# DFS and BFS

Two ways to visit everything that can be reached from a start point. DFS goes deep first and uses a stack. BFS goes level by level and uses a queue.

Contents: [Which one](#which-one) · [Terms](#terms) · [BFS](#bfs) · [DFS](#dfs) · [Recursion or a stack](#recursion-or-a-stack) · [Patterns](#patterns) · [New problems](#new-problems) · [Pitfalls](#pitfalls) · [Practice problems](#practice-problems)

## Which one

| The question asks for | Use | Stop early? | Unmark on the way back? |
|---|---|---|---|
| The fewest steps, all steps cost the same | BFS | Yes, at the target | No |
| The nearest source for every cell | BFS from all sources at once | No | No |
| Something per level of a tree | BFS | Depends | Not needed |
| The number or size of groups | Either | No, mark the whole group | No |
| Can X reach Y | Either | Yes | No |
| A valid order, or a cycle in a directed graph | DFS with three states, or Kahn's algorithm | Yes, on a cycle | No |
| All combinations or arrangements | DFS with backtracking | No | Yes |
| The best value with repeated subproblems | DFS with a cache | No | Not needed |
| A property of a tree built from its children | DFS | Sometimes | Not needed |
| The cheapest path when steps cost different amounts | Neither: Dijkstra | Yes | No |

Every solution answers three questions:

1. What is a node, and what are its neighbors?
2. How is a second visit avoided? With a visited set, by changing the input, or not at all in a tree.
3. Does information go down through parameters, or up through return values?

## Terms

V is the number of nodes and E the number of edges. In code, `u` is often the current node and `v` a neighbor.

| Setting | Time | Space |
|---|---|---|
| Graph | O(V + E) | O(V) |
| Grid with m rows and n columns | O(m n) | O(m n) |
| Tree with n nodes, height h, widest level w | O(n) | DFS O(h), BFS O(w) |

A grid is a graph too. Each cell is a node with at most 4 neighbors.

The examples below use this undirected graph:

```
      A
     / \
    B   C
   / \   \
  D   E---F
```

```python
graph = {
    "A": ["B", "C"],
    "B": ["A", "D", "E"],
    "C": ["A", "F"],
    "D": ["B"],
    "E": ["B", "F"],
    "F": ["C", "E"],
}
```

## BFS

A queue gives back the oldest entry first. So all nodes at distance 1 leave the queue before any node at distance 2, and so on. The first time BFS reaches a node, it has used the fewest edges.

```python
from collections import deque


def bfs_distances(graph, start):
    distance = {start: 0}  # also serves as the visited set
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in distance:
                distance[neighbor] = distance[node] + 1
                queue.append(neighbor)
    return distance
```

From A:

| Node removed | Added | Queue after |
|---|---|---|
| A (0) | B (1), C (1) | B, C |
| B (1) | D (2), E (2) | C, D, E |
| C (1) | F (2) | D, E, F |
| D, E, F (2) | nothing | empty |

The order is A, B, C, D, E, F.

**Mark a node when it is added, not when it is removed.** Otherwise several neighbors can add the same node before it is handled.

### Shortest path

Store where each node was reached from, then walk back from the target.

```python
def shortest_path(graph, start, target):
    parent = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == target:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1]
        for neighbor in graph[node]:
            if neighbor not in parent:
                parent[neighbor] = node
                queue.append(neighbor)
    return None


shortest_path(graph, "A", "F")  # ['A', 'C', 'F']
```

### Level by level

Read the queue length before the inner loop. Those are exactly the nodes of the current level.

```python
def levels(graph, start):
    seen, queue, result = {start}, deque([start]), []
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node)
            for neighbor in graph[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)
        result.append(level)
    return result


levels(graph, "A")  # [['A'], ['B', 'C'], ['D', 'E', 'F']]
```

### Many sources at once

To find the distance to the nearest of several sources, put all of them into the queue at distance 0. One BFS is enough.

```python
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def distance_to_nearest(grid, source):
    """For each cell, the number of steps to the closest cell that holds
    `source`."""
    rows, cols = len(grid), len(grid[0])
    distance = [[None] * cols for _ in range(rows)]
    queue = deque()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == source:
                distance[r][c] = 0
                queue.append((r, c))
    while queue:
        row, col = queue.popleft()
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if 0 <= r < rows and 0 <= c < cols and distance[r][c] is None:
                distance[r][c] = distance[row][col] + 1
                queue.append((r, c))
    return distance


distance_to_nearest(["x..", "...", "..x"], "x")
# [[0, 1, 2], [1, 2, 1], [2, 1, 0]]
```

### Hidden graphs

The nodes can be states and the edges can be moves. Then BFS finds the fewest moves. Example: get from one number to another, where a move adds 1 or doubles.

```python
def fewest_moves(start, target):
    steps = {start: 0}
    queue = deque([start])
    while queue:
        value = queue.popleft()
        if value == target:
            return steps[value]
        for following in (value + 1, value * 2):
            if following <= target and following not in steps:
                steps[following] = steps[value] + 1
                queue.append(following)
    return -1


fewest_moves(3, 13)  # 3, by 3 -> 6 -> 12 -> 13
```

If a state has several parts, such as a position and the keys collected so far, the visited set must store all parts together.

## DFS

DFS follows one branch to its end, then goes back and takes the next one.

```python
def dfs_recursive(graph, start):
    order, visited = [], set()

    def visit(node):
        visited.add(node)
        order.append(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                visit(neighbor)

    visit(start)
    return order


dfs_recursive(graph, "A")  # ['A', 'B', 'D', 'E', 'F', 'C']
```

| Step | Event | Call stack |
|---|---|---|
| 1 | visit A | A |
| 2 | visit B | A, B |
| 3 | visit D, then return | A, B |
| 4 | visit E | A, B, E |
| 5 | visit F | A, B, E, F |
| 6 | visit C from F, its neighbor A is visited | A, B, E, F, C |
| 7 | return to A, its neighbor C is visited | A |

C is a neighbor of A, but DFS reaches it by the long way through B, E and F. That is why DFS does not find shortest paths.

The same with an explicit stack:

```python
def dfs_iterative(graph, start):
    order, visited, stack = [], set(), [start]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        for neighbor in reversed(graph[node]):
            if neighbor not in visited:
                stack.append(neighbor)
    return order
```

`reversed` is needed only to get the same order as the recursive version. A stack returns the last entry first, so without `reversed` the last neighbor is visited first: A, C, F, E, B, D. That is still a valid DFS.

## Recursion or a stack

**The problem with recursion.** Its depth equals the longest path that DFS goes down. Python stops at 1000 calls by default. A tree that is one long chain, or a 300 by 300 grid full of land, goes far beyond that. `sys.setrecursionlimit` raises the limit but not the memory of the real stack, so very deep recursion can crash the process.

**What an explicit stack changes.** It does not save memory in big-O terms. Recursion needs O(V). A stack needs O(V) if you mark on push, and O(E) if you mark on pop, as `dfs_iterative` does. But a list lives on the heap and stores one small entry per step instead of a full call frame.

**When to mark.**

| Mark | Entries on the stack | Order |
|---|---|---|
| when pushed | each node at most once | not always the recursive order |
| when popped | up to one per edge, so duplicates must be skipped | the same as recursion, with `reversed` |

The loop always ends, because each round removes one entry and the visited set limits how many are added. Without a visited check, a cycle keeps both the recursion and the loop going forever.

**Work after the children.** Heights and topological order need the results of the children first. Push each node twice, the second time with a flag.

```python
def postorder(root):
    order, stack = [], [(root, False)]
    while stack:
        node, children_done = stack.pop()
        if node is None:
            continue
        if children_done:
            order.append(node.val)
        else:
            stack += [(node, True), (node.right, False), (node.left, False)]
    return order
```

## Patterns

The tree examples use this class:

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

### 1. Tree, results go up

Each node combines the answers of its children. Examples: [maximum depth](../trees/0104-maximum-depth-of-binary-tree/README.md), [balanced tree](../trees/0110-balanced-binary-tree/README.md).

```python
def count_leaves(node):
    if node is None:
        return 0
    if node.left is None and node.right is None:
        return 1
    return count_leaves(node.left) + count_leaves(node.right)
```

### 2. Tree, information goes down

The parameters describe the path from the root. Examples: [validate a search tree](../trees/0098-validate-binary-search-tree/README.md), path sums.

```python
def has_path_sum(node, remaining):
    """Is there a path from the root to a leaf whose values add up to
    `remaining`?"""
    if node is None:
        return False
    remaining -= node.val
    if node.left is None and node.right is None:
        return remaining == 0
    return (has_path_sum(node.left, remaining)
            or has_path_sum(node.right, remaining))
```

### 3. Return one value, record another

The parent needs the height. The answer is the longest path that bends at some node. So return the first and record the second.

```python
def diameter(root):
    """Edges on the longest path between any two nodes."""
    best = 0

    def height(node):
        nonlocal best
        if node is None:
            return 0
        left, right = height(node.left), height(node.right)
        best = max(best, left + right)
        return 1 + max(left, right)

    height(root)
    return best
```

### 4. Groups

Start a search from every node that is not visited yet. Each search marks one whole group. This works for graphs and for grids, such as [number of islands](../graphs/0200-number-of-islands/README.md).

```python
def group_sizes(nodes, neighbors):
    """`neighbors` is a function that returns the neighbors of a node."""
    visited, sizes = set(), []
    for start in nodes:
        if start in visited:
            continue
        visited.add(start)
        stack, size = [start], 0
        while stack:
            node = stack.pop()
            size += 1
            for neighbor in neighbors(node):
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        sizes.append(size)
    return sizes
```

Do not leave a group early, even if the answer for it is already known. Cells that are not marked are counted again later as a new group.

### 5. Copy a graph

A dictionary from old nodes to new nodes is also the visited set. Store the copy before following its neighbors. Otherwise a cycle never ends.

```python
class GraphNode:
    def __init__(self, val, neighbors=None):
        self.val = val
        self.neighbors = neighbors or []


def clone(node):
    copies = {}

    def copy(original):
        if original not in copies:
            copies[original] = GraphNode(original.val)
            copies[original].neighbors = [copy(n) for n in original.neighbors]
        return copies[original]

    return copy(node) if node else None
```

### 6. Cycles and order in a directed graph

One visited set is not enough, because a node can be reached twice without a cycle. Use three states. A cycle exists only if DFS meets a node that is still in progress. See [course schedule](../graphs/0207-course-schedule/README.md) for Kahn's algorithm, which needs no recursion.

```python
def topological_order(edges):
    """`edges[u]` lists the nodes that must come after u. Returns None if there
    is a cycle."""
    NEW, IN_PROGRESS, DONE = 0, 1, 2
    state, order = dict.fromkeys(edges, NEW), []

    def visit(node):
        state[node] = IN_PROGRESS
        for following in edges[node]:
            if state[following] == IN_PROGRESS:
                return False
            if state[following] == NEW and not visit(following):
                return False
        state[node] = DONE
        order.append(node)
        return True

    for node in edges:
        if state[node] == NEW and not visit(node):
            return None
    return order[::-1]


topological_order({"mix": ["bake"], "heat": ["bake"], "bake": ["eat"],
                   "eat": []})
# ['heat', 'mix', 'bake', 'eat']
```

A node is added to the list only after everything that must follow it. So the reversed list has every node before the nodes that depend on it.

### 7. Backtracking

Choose, explore, undo. Here a mark is removed on the way back, because another path may use the same item. See [letter combinations](../backtracking/0017-letter-combinations/README.md).

```python
def permutations(items):
    result, path, used = [], [], [False] * len(items)

    def backtrack():
        if len(path) == len(items):
            result.append(path[:])  # a copy, because path keeps changing
            return
        for i, item in enumerate(items):
            if used[i]:
                continue
            used[i] = True
            path.append(item)
            backtrack()
            path.pop()
            used[i] = False

    backtrack()
    return result
```

| Variant | Change |
|---|---|
| Combinations | pass a start index, loop from it, call `backtrack(i + 1)` |
| Combinations that may repeat an item | the same, but call `backtrack(i)` |
| Subsets | store a copy in every call, not only at full length |
| Search for a word in a grid | mark the cell, try its neighbors, restore the cell |

### 8. DFS with a cache

If different paths lead to the same subproblem, store its answer. This is safe when the states have no cycles and the answer depends only on the state, not on the path to it.

```python
from functools import cache


def longest_increasing_path(grid):
    rows, cols = len(grid), len(grid[0])

    @cache
    def longest_from(row, col):
        best = 1
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if 0 <= r < rows and 0 <= c < cols and grid[r][c] > grid[row][col]:
                best = max(best, 1 + longest_from(r, c))
        return best

    return max(longest_from(r, c) for r in range(rows) for c in range(cols))


longest_increasing_path([[1, 2], [4, 3]])  # 4
```

No visited set is needed. Each step goes to a larger value, so a path can never return.

## New problems

**1. Read the limits.** They show how much work is possible.

| Size | Possible | Often |
|---|---|---|
| n up to about 10 | O(n!) | try all orders |
| n up to about 20 | O(2^n) | try all subsets |
| 10^5 nodes or more | O(V + E) | one traversal, without recursion |

**2. Find the graph.** Name the nodes and the edges. Are the edges directed? Can there be a cycle? Words such as connected, region, reachable, depends on and nested point to a graph.

**3. Say what the function returns.** One sentence: "`dfs(x)` returns ... for the part below x". If the final answer is something else, record it on the side, as in pattern 3.

**4. Set the end cases and the marks.** Out of bounds, empty node, visited, target reached.

### Example

Machines 0 to n - 1 are linked by cables. Some machines are faulty. Find the size of the largest network without a faulty machine.

Nodes are machines and edges are cables, with no direction. A network is a group, so this is pattern 4. The search has to report two things: the size, and whether a faulty machine was seen. After a faulty machine is found, the search must still finish the network. Otherwise the rest would count as a healthy network later.

```python
def largest_healthy_network(n, cables, faulty):
    linked = [[] for _ in range(n)]
    for a, b in cables:
        linked[a].append(b)
        linked[b].append(a)
    faulty, visited, best = set(faulty), set(), 0
    for start in range(n):
        if start in visited:
            continue
        visited.add(start)
        stack, size, healthy = [start], 0, True
        while stack:
            machine = stack.pop()
            size += 1
            healthy = healthy and machine not in faulty
            for other in linked[machine]:
                if other not in visited:
                    visited.add(other)
                    stack.append(other)
        if healthy:
            best = max(best, size)
    return best


# 2, the network of 3 and 4
largest_healthy_network(6, [(0, 1), (1, 2), (3, 4)], [2])
```

O(n + number of cables) time and space.

## Pitfalls

- No visited check in a graph with cycles.
- In BFS, marking on removal. Nodes are then added several times.
- `list.pop(0)` as a queue. It is O(n). Use `deque.popleft()`.
- DFS for the fewest steps.
- BFS when steps have different costs. Use Dijkstra, as in [swim in rising water](../graphs/0778-swim-in-rising-water/README.md).
- Leaving out `0 <=` in a bounds check. Python accepts negative indices without an error.
- One start node only, when the graph can have several parts.
- Storing `path` instead of a copy.
- A tree given as an undirected list of edges. Each child lists its parent as a neighbor, so skip the parent.

## Practice problems

| Problem | Pattern |
|---|---|
| [102. Level Order Traversal](../trees/0102-level-order-traversal/README.md) | BFS by level |
| [111. Minimum Depth of Binary Tree](https://leetcode.com/problems/minimum-depth-of-binary-tree/) | BFS, stop at the first leaf |
| [994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) | BFS from many sources |
| [542. 01 Matrix](https://leetcode.com/problems/01-matrix/) | BFS from many sources |
| [1091. Shortest Path in Binary Matrix](https://leetcode.com/problems/shortest-path-in-binary-matrix/) | BFS on a grid |
| [127. Word Ladder](https://leetcode.com/problems/word-ladder/) | BFS on a hidden graph |
| [112. Path Sum](https://leetcode.com/problems/path-sum/) | Tree, information goes down |
| [543. Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/) | Return one value, record another |
| [124. Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/) | Return one value, record another |
| [236. Lowest Common Ancestor](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) | Tree, results go up |
| [695. Max Area of Island](https://leetcode.com/problems/max-area-of-island/) | Groups |
| [130. Surrounded Regions](https://leetcode.com/problems/surrounded-regions/) | Groups, start from the border |
| [417. Pacific Atlantic Water Flow](https://leetcode.com/problems/pacific-atlantic-water-flow/) | Search from two borders |
| [133. Clone Graph](https://leetcode.com/problems/clone-graph/) | Copy a graph |
| [210. Course Schedule II](https://leetcode.com/problems/course-schedule-ii/) | Topological order |
| [79. Word Search](https://leetcode.com/problems/word-search/) | Backtracking on a grid |
| [46. Permutations](https://leetcode.com/problems/permutations/) | Backtracking |
| [329. Longest Increasing Path in a Matrix](https://leetcode.com/problems/longest-increasing-path-in-a-matrix/) | DFS with a cache |
