# 110. Balanced Binary Tree
<!-- id: lc-110 | difficulty: Easy | related: lc-104, lc-98, lc-102 -->

## Problem

Decide whether a binary tree is height-balanced: at every node, the heights of the left and right subtrees differ by at most 1. The tree has 0 to 5,000 nodes. [Full problem on LeetCode](https://leetcode.com/problems/balanced-binary-tree/).

Example: this tree is not balanced. Both sides of the root have height 3, but each node B has heights 2 and 0 below it.

```
        A
       / \
      B   B
     /     \
    C       C
   /         \
  D           D
```

Code: [balanced_binary_tree.py](balanced_binary_tree.py)

## Ask first

| Question | Why it matters |
|---|---|
| Does the rule hold at every node, or only at the root? | At every node. The tree above passes a check at the root only. |
| Is an empty tree balanced? | Yes. |
| Only true or false? | Yes. Returning the bad node is a common follow-up. |
| Can values repeat? | Yes, so a value cannot identify a node. |
| How deep can the tree be? | A chain of 5,000 nodes is too deep for Python's default recursion limit of 1000. |

## Key idea

A node needs only two facts from each child: is its subtree balanced, and how high is it. Both fit into one return value. Return the height if the subtree is balanced, and -1 if it is not. Heights are never negative, so -1 is free to use.

## Approaches

n is the number of nodes, h the height.

| Approach | Function | Time | Space |
|---|---|---|---|
| Measure both heights at every node | `is_balanced_top_down` | O(n log n) if balanced, O(n^2) as a safe upper bound | O(h) |
| Return the height upward, or -1 | `is_balanced` | O(n) | O(h) |

**What the first version wastes.** It walks each node again for every ancestor it checks. The `and` stops at the first failure, so a plain chain fails at the root and costs only O(n).

**Why O(n) is the best possible.** To answer `True`, every node must be visited, because a node that was skipped could break the balance.

**How high can a balanced tree be?** Count levels. The smallest balanced tree with h levels has a root, one side with h - 1 levels and one side with h - 2 levels:

$$N(h) = N(h-1) + N(h-2) + 1, \quad N(1) = 1, \quad N(2) = 2$$

This grows like the Fibonacci numbers, so the height is O(log n), at most about $1.44 \log_2 n$. N(17) = 4,180 and N(18) = 6,764. A balanced tree with at most 5,000 nodes therefore has at most 17 levels.

## Pitfalls

- Checking only the root.
- Computing `1 + max(left, right)` before testing for -1. A good height on the other side then hides the failure.
- Calling a height function at every node and still claiming O(n).
- Storing heights in a dictionary with the node value as the key. Values repeat.
- Mixing heights counted in nodes and in edges.
- Confusing balanced with complete, full or perfect. Those are different rules.

## Follow-ups

**Allow a difference of k.** Replace 1 with k in the comparison.

## Mock interview

**Interviewer:** Given the root of a binary tree, decide whether it is height-balanced.

**Candidate:** I want to check the definition. At every node, the heights of the left and right subtrees differ by at most 1. Every node, not only the root?

**Interviewer:** Every node.

**Candidate:** That matters. Take a root A with a chain of three nodes going left and a chain of three nodes going right. Both sides have height 3, so the root looks fine. But the top node of each chain has heights 2 and 0 below it.

**Interviewer:** Right, that tree is not balanced.

**Candidate:** Is an empty tree balanced, and do I return only a boolean?

**Interviewer:** Yes to both.

**Candidate:** The values play no role, and they can repeat?

**Interviewer:** Correct.

**Candidate:** How many nodes can there be?

**Interviewer:** Up to 5,000.

**Candidate:** Then a chain could be 5,000 levels deep, and Python's default recursion limit is 1000. May I start with recursion and deal with that later?

**Interviewer:** Yes.

**Candidate:** The direct solution copies the definition. A helper computes the height of a subtree. At each node I compute both heights, compare them, and then check both children the same way.

```python
def is_balanced_top_down(root):
    def height(node):
        return 1 + max(height(node.left), height(node.right)) if node else 0

    if root is None:
        return True
    return (abs(height(root.left) - height(root.right)) <= 1
            and is_balanced_top_down(root.left)
            and is_balanced_top_down(root.right))
```

**Interviewer:** What does it cost?

**Candidate:** Each node is walked again for every ancestor that is checked. In a balanced tree that is O(log n) ancestors, so O(n log n). In general O(n^2) is a safe upper bound, since each of the n nodes can start a height computation of O(n). A plain chain is cheap, because the root fails at once.

**Interviewer:** Can you do better?

**Candidate:** Yes. The recursion visits the children anyway, so they can hand their heights up. I use one postorder pass. Each call returns the height of its subtree, or -1 if something below is unbalanced. The parent compares the two numbers. Every node is visited once, so O(n).

**Interviewer:** Code it.

**Candidate:**

```python
def is_balanced(root):
    def height(node):
        if node is None:
            return 0
        left = height(node.left)
        if left == -1:
            return -1
        right = height(node.right)
        if right == -1 or abs(left - right) > 1:
            return -1
        return 1 + max(left, right)

    return height(root) != -1
```

I check for -1 before I use a height. If the left side fails, the right side is not visited at all.

**Interviewer:** Why -1 and not a pair of values?

**Candidate:** A pair `(balanced, height)` works too and is more explicit. The single number is shorter, and -1 cannot be confused with a real height.

**Interviewer:** Trace it on the tree with the two chains.

**Candidate:** I call them A at the root, then B, C, D going left.

| Node | Left height | Right height | Returns |
|---|---|---|---|
| D | 0 | 0 | 1 |
| C | 1 | 0 | 2 |
| B | 2 | 0 | -1, the difference is 2 |
| A | -1 | not computed | -1 |

The result is -1, so the function returns `False`. The right chain is never visited.

**Interviewer:** Which other cases would you test?

**Candidate:** An empty tree: height 0, so `True`. One node: `True`. A root with one child: heights 1 and 0, so `True`. A root with a chain of two on one side: heights 2 and 0, so `False`. And random trees, where I compare the fast version with the direct one.

**Interviewer:** Final complexity?

**Candidate:** O(n) time. O(h) space for the call stack: O(log n) for a balanced tree, O(n) for a chain. O(n) time is optimal, because I must see every node before I can say it is balanced.

**Interviewer:** Now the 5,000-node chain.

**Candidate:** The recursion would raise `RecursionError`. Raising the limit is a quick fix, but it can crash the process if the real stack runs out. I would switch to a postorder walk with my own stack. I push each node twice. The first time I pop it, I push it back with a flag and then push its children. The second time, both child heights are known, and I can compare them. I store heights by node object, because values repeat.

```python
def is_balanced_iterative(root):
    height = {None: 0}
    stack = [(root, False)]
    while stack:
        node, children_done = stack.pop()
        if node is None:
            continue
        if not children_done:
            stack += [(node, True), (node.right, False), (node.left, False)]
            continue
        left, right = height[node.left], height[node.right]
        if abs(left - right) > 1:
            return False
        height[node] = 1 + max(left, right)
    return True
```

There is also a trick that uses the size limit. The smallest balanced tree with 18 levels has 6,764 nodes. So with at most 5,000 nodes, a balanced tree has at most 17 levels. If the search reaches level 18, I can return false. Then the recursion never gets deep. I would only mention it, because it depends on this exact limit.

**Interviewer:** Suppose nodes are inserted all the time, and I ask after each insert whether the tree is balanced.

**Candidate:** I would store the height in each node. A new leaf can only change the heights of its ancestors, so I walk up and update them, O(h) per insert. I also keep a count of unbalanced nodes and change it when a node switches state. The answer is then "is the count zero", in O(1). An AVL tree does the same bookkeeping and adds rotations, which keep h at O(log n).

**Interviewer:** What if I want the node that breaks the rule?

**Candidate:** The same walk. The first node that fails has subtrees that both passed, so nothing below it is unbalanced. I store that node, return -1 upward and stop. If you want all such nodes, I drop the early exit, always return the true height, and collect every node that fails.
