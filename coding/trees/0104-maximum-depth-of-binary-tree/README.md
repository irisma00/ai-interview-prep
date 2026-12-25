# 104. Maximum Depth of Binary Tree
<!-- id: lc-104 | difficulty: Easy | related: lc-110, lc-102, lc-98 -->

## Problem

Given the root of a binary tree, return the number of nodes on the longest path from the root down to a leaf. The tree has 0 to 10,000 nodes. [Full problem on LeetCode](https://leetcode.com/problems/maximum-depth-of-binary-tree/).

Example: the longest path here is 5, 8, 6, 7, so the depth is 4.

```
    5
   / \
  2   8
     /
    6
     \
      7
```

Code: [maximum_depth.py](maximum_depth.py)

## Ask first

| Question | Why it matters |
|---|---|
| Can the tree be empty? | Yes. The answer is then 0. |
| Is depth counted in nodes or in edges? | In nodes. A single node has depth 1. |
| Is the tree balanced? | No promise. The height can equal n. |
| How many nodes? | 10,000 is small for time, but a chain that long is too deep for Python recursion. |

## Key idea

The depth of a tree is 1 plus the larger depth of its two subtrees. An empty tree has depth 0. That sentence is already the recursive solution.

## Approaches

n is the number of nodes, h the height, w the size of the widest level.

| Approach | Function | Time | Space |
|---|---|---|---|
| List every path from root to leaf, keep the longest | not in the file | O(n * h) | O(n * h) |
| Recursive DFS | `max_depth` | O(n) | O(h) |
| BFS, count the levels | `max_depth_bfs` | O(n) | O(w) |
| DFS with an explicit stack | `max_depth_stack` | O(n) | O(h) |

**Why O(n) is the best possible.** Every node must be visited. A skipped node could have the longest chain below it.

**DFS or BFS.** The time is the same. The memory is not. These are the peak sizes for 10,000 nodes:

| Tree shape | BFS queue | Explicit stack | Recursive calls |
|---|---|---|---|
| Complete tree, 14 levels | 5,000 | 13 | 14 levels deep |
| Chain, 10,000 levels | 1 | 1 | 10,000 levels deep, fails in Python |

On a chain, the stack version holds one entry because each node carries its own depth. No parent has to wait for a result. In the recursive version every ancestor waits for its children.

**Why BFS works for the maximum.** BFS is known for shortest paths, but it visits a tree level by level. For the minimum depth it can stop at the first leaf. For the maximum depth it runs to the end and counts the levels. In a general graph this does not give the longest path. It works in a tree because there is only one path to each node.

## Pitfalls

- No check for an empty root.
- Counting edges instead of nodes, which is off by one.
- BFS without fixing `len(queue)` at the start of a level. The loop then counts nodes, not levels.
- Using `list.pop(0)` as a queue. Each call is O(n). `deque.popleft()` is O(1).
- Saying that the recursion uses O(1) space. The call stack is O(h).

## Follow-ups

**What is the longest path between any two nodes?** ([LeetCode 543](https://leetcode.com/problems/diameter-of-binary-tree/)) Compute heights as before. At each node, the longest path that bends there has `left + right` edges. Keep the best one in a separate variable.

**What if a node has many children?** Take the maximum over all children, and use 0 if there are none: `1 + max((depth(c) for c in node.children), default=0)`.

**What if the tree is split across machines?** Each machine computes the depth of its own subtrees. The results combine upward with the same rule.

## Mock interview

**Interviewer:** I give you a binary tree. Tell me how many levels it has: the number of nodes on the longest path from the root to a leaf.

**Candidate:** Let me draw an example. The root is 5 with children 2 and 8. Node 8 has a left child 6, and 6 has a right child 7. The longest path is 5, 8, 6, 7, so I return 4. Correct?

**Interviewer:** Yes.

**Candidate:** Can the root be empty?

**Interviewer:** It can.

**Candidate:** Then I return 0. A single node gives 1, because we count nodes?

**Interviewer:** Right.

**Candidate:** Is it a plain binary tree, or a search tree?

**Interviewer:** Plain. The values do not matter.

**Candidate:** How many nodes, and is the tree balanced?

**Interviewer:** Up to 10,000, and no promise about balance. Why do you ask?

**Candidate:** Time is no problem at that size. But in a chain the height equals n, and recursion goes as deep as the height. Python stops at 1000 calls by default. I will come back to that.

**Interviewer:** Good. How would you start?

**Candidate:** The most direct way is to list every path from the root to a leaf and return the longest length. In the example the paths are [5,2] and [5,8,6,7]. Copying paths costs up to O(h) per node, so O(n * h) time and memory. I also do not need the paths, only their lengths.

**Interviewer:** Can you do better?

**Candidate:** Yes. The depth of a tree is 1 plus the larger depth of its two subtrees, and an empty tree has depth 0. Each node is visited once, so it is O(n) time. The call stack takes O(h) space. O(n) cannot be beaten, because a node that I skip could have a long chain below it.

**Interviewer:** Write it.

**Candidate:**

```python
def max_depth(root):
    if root is None:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))
```

**Interviewer:** Trace your example.

**Candidate:** I follow the calls from the bottom up.

- Node 7 is a leaf: 1 + max(0, 0) = 1.
- Node 6 has no left child and depth 1 on the right: 1 + max(0, 1) = 2.
- Node 8 has depth 2 on the left: 1 + max(2, 0) = 3.
- Node 2 is a leaf: 1.
- Node 5: 1 + max(1, 3) = 4.

That matches. An empty tree returns 0 and a single node returns 1.

**Interviewer:** Would this pass on a chain of 10,000 nodes?

**Candidate:** Not in Python with default settings. It raises `RecursionError`. I could raise the limit with `sys.setrecursionlimit`, but very deep recursion can still use up the real stack and crash the process. An iterative version is safer.

**Interviewer:** Show me one.

**Candidate:** I will use BFS and count the levels.

```python
def max_depth_bfs(root):
    queue = deque([root] if root else [])
    depth = 0
    while queue:
        depth += 1
        for _ in range(len(queue)):  # exactly the nodes of this level
            node = queue.popleft()
            queue.extend(child for child in (node.left, node.right) if child)
    return depth
```

`range(len(queue))` is fixed before the inner loop starts, so each pass of the outer loop handles exactly one level. I use a `deque` because removing the first item of a list is O(n).

**Interviewer:** Walk through the example again.

**Candidate:** The queue starts as [5].

| Level | Nodes removed | Queue after the level |
|---|---|---|
| 1 | 5 | [2, 8] |
| 2 | 2, 8 | [6] |
| 3 | 6 | [7] |
| 4 | 7 | [] |

The queue is empty after level 4, so I return 4.

**Interviewer:** How do the two compare?

**Candidate:** Both are O(n) time. DFS keeps one path, so O(height) memory. BFS keeps one level, so O(width). In a complete tree with 10,000 nodes the queue reaches 5,000 nodes, while DFS is 14 calls deep. In a chain the queue holds one node, and the recursion is 10,000 calls deep.

**Interviewer:** Can you get the small memory of DFS without the recursion risk?

**Candidate:** Yes, with my own stack. Each entry carries its depth, so I never go back to a parent.

```python
def max_depth_stack(root):
    stack = [(root, 1)] if root else []
    best = 0
    while stack:
        node, depth = stack.pop()
        best = max(best, depth)
        stack.extend((child, depth + 1)
                     for child in (node.left, node.right) if child)
    return best
```

**Interviewer:** What tests would you write?

**Candidate:** An empty tree gives 0. One node gives 1. The example, where the deepest leaf is on one side, gives 4. Chains to the left and to the right with more than 1000 nodes check the recursion problem. A complete tree checks the memory of BFS.

**Interviewer:** How would you change this to find the minimum depth?

**Candidate:** I cannot just swap `max` for `min`. Take a root with only a right child. The missing left side has depth 0, so I would get 1. But the root is not a leaf, and the only leaf is at depth 2. If one child is missing, I have to follow the other one. BFS is better here: the first leaf it removes is the closest one, so it can stop early. This is [LeetCode 111](https://leetcode.com/problems/minimum-depth-of-binary-tree/).

```python
def min_depth(root):
    queue = deque([(root, 1)] if root else [])
    while queue:
        node, depth = queue.popleft()
        if not node.left and not node.right:
            return depth
        queue.extend((child, depth + 1)
                     for child in (node.left, node.right) if child)
    return 0
```

**Interviewer:** And how would you check that a tree is height-balanced?

**Candidate:** I would use the same recursion on heights. As soon as the two sides of a node differ by more than 1, I return -1, and every parent passes that -1 up. It stays O(n), because each height is computed once. That is [110. Balanced Binary Tree](../0110-balanced-binary-tree/README.md).
