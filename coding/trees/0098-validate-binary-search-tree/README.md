# 98. Validate Binary Search Tree
<!-- id: lc-98 | difficulty: Medium | related: lc-104, lc-110, lc-102 -->

## Problem

Given the root of a binary tree, decide whether it is a valid binary search tree. For every node, all values in its left subtree must be smaller and all values in its right subtree must be larger. The tree has 1 to 10,000 nodes. [Full problem on LeetCode](https://leetcode.com/problems/validate-binary-search-tree/).

Example: this tree is not valid. The 4 is smaller than its parent 8, which is fine, but it sits in the right subtree of 5.

```
    5
   / \
  3   8
     / \
    4   9
```

Code: [validate_bst.py](validate_bst.py)

## Ask first

| Question | Why it matters |
|---|---|
| Are equal values allowed? | Here they are not. This decides between `<` and `<=`. |
| Does the rule cover the whole subtree, or only the children? | The whole subtree. This is the main trap. |
| What is the range of the values? | They can be the smallest and largest 32-bit integers, so those cannot serve as "no limit". |
| Can the tree be empty? | Not here. The code returns `True` for an empty tree. |
| Can the tree be very deep? | 10,000 nodes in a chain exceed Python's default recursion limit of 1000. |

## Key idea

Each step down the tree adds a limit. Going left from a node with value `v` means "stay below `v`". Going right means "stay above `v`". So every node has an open range `(low, high)` set by its ancestors, and the tree is valid when every node is inside its range.

There is a second view: an inorder walk (left, node, right) of a binary search tree visits the values in strictly increasing order. The reverse is true as well, so checking the order is enough.

## Approaches

n is the number of nodes and h is the height.

| Approach | Function | Time | Space |
|---|---|---|---|
| Compare each node with all values below it | `is_valid_bst_brute` | up to O(n^2) comparisons, see below | O(n) or more |
| Inorder walk with a stack | `is_valid_bst_inorder` | O(n) | O(h) |
| Pass a range down | `is_valid_bst` | O(n) | O(h) |

**Brute force.** It follows the definition directly. A node is compared once with each of its ancestors, so a chain needs about n^2 / 2 comparisons. This version also builds the value lists by joining smaller lists at every level. On a chain that copying alone adds up to O(n^3).

**Why the range check is correct.** If a node is outside its range, it breaks the rule for the ancestor that set that limit. If every node is inside its range, then for any ancestor `a` and any node in its left subtree, the range has an upper limit of at most `a.val`. The right side is the same. So the rule holds everywhere.

**Why the inorder check is correct.** In a valid tree, everything left of a node is printed before it and everything right of it after, so the order is increasing. If the order is strictly increasing, every value printed before a node is smaller, and that includes its whole left subtree. The right side is the same.

**Why O(n) is the best possible.** To answer `True`, every node must be read. Any node that was skipped could break the rule.

## Pitfalls

- Checking only `left.val < node.val < right.val`. The tree above passes that check.
- Using `<=` where equal values are not allowed.
- Using a 32-bit minimum or maximum as "no limit" in Java or C++. A node may have exactly that value. Use a wider type or null. In Python, `float("-inf")` compares correctly with any integer.
- Testing `if previous` instead of `if previous is not None`. A previous value of 0 would be skipped.
- Resetting the range instead of narrowing it. Going right must keep the old `high`.

## Follow-ups

**What if equal values may appear in the right subtree?** Change the check to `low <= root.val < high`, with the same calls. For the inorder version, comparing neighbors is no longer enough: a duplicate in the left subtree and one in the right subtree print the same order.

**Can it be done with O(1) extra space?** A Morris traversal walks inorder by temporarily linking nodes back to their successors. It changes the tree while it runs and must restore it.

## Mock interview

**Interviewer:** Given the root of a binary tree, tell me whether it is a valid binary search tree.

**Candidate:** To restate: for every node, everything in the left subtree is smaller, and everything in the right subtree is larger. Is that for the whole subtree, not only the direct children?

**Interviewer:** The whole subtree.

**Candidate:** Are duplicates allowed?

**Interviewer:** No. Strictly smaller and strictly larger.

**Candidate:** What range do the values have, and how many nodes are there?

**Interviewer:** Any 32-bit signed integer, and up to 10,000 nodes.

**Candidate:** Is the tree balanced?

**Interviewer:** You cannot assume that. Why?

**Candidate:** If I recurse, the depth equals the height. A chain of 10,000 nodes goes past Python's default limit of 1000. I will come back to that. And if I am given an empty tree, I will return true.

**Interviewer:** Fine.

**Candidate:** One idea that looks right but is wrong: check that each node is larger than its left child and smaller than its right child. Take a root 5 with children 3 and 8, where 8 has children 4 and 9. Every parent and child pair is in order, but 4 is in the right subtree of 5.

**Interviewer:** Good. So what is a correct first solution?

**Candidate:** Follow the definition. At each node, collect all values on the left and check that they are smaller, collect all values on the right and check that they are larger, then do the same for both children. Each node is compared with every ancestor. For a chain that is about n^2 / 2 comparisons, 50 million for 10,000 nodes, plus the cost of building the lists.

**Interviewer:** How do you improve it?

**Candidate:** The work repeats because each ancestor looks at the same nodes again. I can turn it around and give each node what its ancestors require. All those rules shrink to two numbers: the largest lower limit and the smallest upper limit. The root has no limits. Going left, the upper limit becomes the node's value. Going right, the lower limit becomes the node's value. Then each node needs one check.

**Interviewer:** Write it.

**Candidate:**

```python
def is_valid_bst(root, low=float("-inf"), high=float("inf")):
    if root is None:
        return True
    if not low < root.val < high:
        return False
    return (is_valid_bst(root.left, low, root.val)
            and is_valid_bst(root.right, root.val, high))
```

I start with minus and plus infinity, so a node that holds the smallest 32-bit integer is still accepted.

**Interviewer:** Walk through your example.

**Candidate:**

| Node | Range | Result |
|---|---|---|
| 5 | (-inf, inf) | inside |
| 3 | (-inf, 5) | inside, both children are empty |
| 8 | (5, inf) | inside |
| 4 | (5, 8) | 4 is not above 5, return `False` |

The `and` stops there, so node 9 is never visited. The answer is `False`.

**Interviewer:** What is the complexity?

**Candidate:** O(n) time, because each node is checked once. O(h) space for the call stack: O(log n) if the tree is balanced, O(n) if it is a chain.

**Interviewer:** You mentioned the recursion limit.

**Candidate:** Yes. The ranges also work without recursion, if I keep `(node, low, high)` entries on a stack:

```python
def is_valid_bst_stack(root):
    stack = [(root, float("-inf"), float("inf"))]
    while stack:
        node, low, high = stack.pop()
        if node is None:
            continue
        if not low < node.val < high:
            return False
        stack.append((node.left, low, node.val))
        stack.append((node.right, node.val, high))
    return True
```

I can also avoid recursion with an inorder walk and my own stack. A tree is a valid search tree exactly when its inorder values are strictly increasing, so I only need to remember the previous value.

```python
def is_valid_bst_inorder(root):
    stack, node, previous = [], root, None
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        if previous is not None and node.val <= previous:
            return False
        previous = node.val
        node = node.right
    return True
```

The inner loop goes as far left as it can. Then I pop a node, compare it with the previous value, and move to its right child. I test `previous is not None`, because 0 is a valid value.

**Interviewer:** What does it do on the same tree?

**Candidate:** It visits 3, 5, 4. At 4 the previous value is 5, so it returns `False`.

**Interviewer:** Why is increasing order enough to prove the tree is valid?

**Candidate:** The walk visits the whole left subtree of a node before the node, and the whole right subtree after it. If the full sequence is strictly increasing, everything on the left is smaller and everything on the right is larger. That holds for every node, which is the definition.

**Interviewer:** Which tests would you run?

**Candidate:** A single node. The tree above. A root 2 with a left child 2, which must be false because of the duplicate. A node with the smallest or largest 32-bit value. A chain of 10,000 nodes for the inorder version.

**Interviewer:** Suppose two nodes in a valid tree were swapped. How would you find them?

**Candidate:** The inorder sequence is then sorted except for those two values. I look for places where the value drops. The larger one of the first drop is one swapped node. The smaller one of the last drop is the other. If the two are neighbors in the order, there is just one drop and it contains both. Then I swap their values back. It is one O(n) pass. This is [LeetCode 99](https://leetcode.com/problems/recover-binary-search-tree/).

**Interviewer:** And if I want the size of the largest valid subtree?

**Candidate:** The range idea goes top down and does not fit, because the root may be invalid. I would go bottom up. Each call returns whether the subtree is valid, its size, its minimum and its maximum. The parent is valid if both children are valid and its value lies between the left maximum and the right minimum. It combines the two results in constant time, so it stays O(n).
