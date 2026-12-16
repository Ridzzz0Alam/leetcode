# 08. Trees (Binary Trees & BSTs)

> A tree has one root and no cycles. Each binary tree node holds a value and up to two children. Nearly every tree problem comes down to picking the right traversal and deciding what each call returns to its parent.

## Quick summary

- **Recursive DFS** combines answers from the left and right subtrees.
- **BFS with a queue** visits nodes level by level.
- In-order traversal of a **BST** visits values in sorted order.
- Decide what each recursive call returns (height, sum, validity, or a node) and keep a `nonlocal` variable when the answer combines both subtrees (like diameter or max path sum).

## Recognize it

- The input is `TreeNode` or "root of a binary tree".
- "depth", "height", "diameter", "path", "ancestor", "subtree", "balanced", "level"
- "BST" or "binary search tree", which gives you sorted order

## Core concepts

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

- `lc test` injects `TreeNode` and builds the tree from level-order arrays like `[1, 2, 3, null, 4]`.
- **Depth** is distance from the root, **height** is the longest downward path to a leaf, and a **leaf** is a node with no children.
- Pre-order (node, left, right) is great for copying or serializing a tree.
- In-order (left, node, right) visits a BST in sorted order.
- Post-order (left, right, node) solves children before the parent, which fits height, subtree sums, and tree DP.
- BFS uses a queue and processes one level at a time.
- Tree DFS starting from the root needs no `visited` set because a tree has no cycles and no edges back to parents.

### Binary Search Tree (BST)

For every node, all values in its left subtree are strictly less than `node.val`, and all values in its right subtree are strictly greater than `node.val`. This applies to the **entire** subtrees, not only the direct children, so validation passes an allowed `(lo, hi)` range down.

- Search, insert, and delete take O(h) time where `h` is height. That is O(log n) when balanced and O(n) on a skewed chain.
- To delete a node with two children, replace its value with its **in-order successor** (the smallest node in its right subtree), then delete that successor.
- For the k-th smallest value, run an in-order traversal with a counter.
- For LCA in a BST, walk down from the root while both targets sit on the same side.

## Templates

### 1. Recursive DFS (#104 Maximum Depth)

```python
def max_depth(root):
    if root is None:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))
```

### 2. Return one value, track a global best (#543 Diameter)

```python
def diameter_of_binary_tree(root):
    best = 0

    def height(node):
        nonlocal best
        if node is None:
            return 0
        left = height(node.left)
        right = height(node.right)
        best = max(best, left + right)     # longest path passing through this node
        return 1 + max(left, right)

    height(root)
    return best
```

### 3. Balanced check with early stop (#110)

```python
def is_balanced(root):
    def height(node):
        if node is None:
            return 0
        left = height(node.left)
        if left < 0:
            return -1                      # -1 means unbalanced, stop early
        right = height(node.right)
        if right < 0 or abs(left - right) > 1:
            return -1
        return 1 + max(left, right)

    return height(root) >= 0
```

### 4. BFS level order (#102)

```python
from collections import deque

def level_order(root):
    res = []
    q = deque([root]) if root else deque()
    while q:
        level = []
        for _ in range(len(q)):            # exact count of nodes on this level
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        res.append(level)
    return res
```

### 5. Validate a BST with bounds (#98)

```python
def is_valid_bst(root, lo=float("-inf"), hi=float("inf")):
    if root is None:
        return True
    if not lo < root.val < hi:
        return False
    return is_valid_bst(root.left, lo, root.val) and is_valid_bst(root.right, root.val, hi)
```

### 6. LCA of a binary tree (#236)

```python
def lowest_common_ancestor(root, p, q):
    if root is None or root is p or root is q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    if left and right:          # one target on each side means this node is LCA
        return root
    return left or right
```

### 7. Build a tree from pre-order and in-order (#105)

```python
def build_tree(preorder, inorder):
    idx = {v: i for i, v in enumerate(inorder)}     # value -> index in inorder
    pre = iter(preorder)

    def build(lo, hi):                              # inorder slice [lo, hi]
        if lo > hi:
            return None
        val = next(pre)                             # next pre-order value is the root
        i = idx[val]
        node = TreeNode(val)
        node.left = build(lo, i - 1)                # build left first (pre-order)
        node.right = build(i + 1, hi)
        return node

    return build(0, len(inorder) - 1)
```

### 8. Insert into a BST (#701)

```python
def insert_into_bst(root, val):
    if root is None:
        return TreeNode(val)
    if val < root.val:
        root.left = insert_into_bst(root.left, val)
    else:
        root.right = insert_into_bst(root.right, val)
    return root
```

### 9. Serialize and deserialize with pre-order (#297)

```python
class Codec:
    def serialize(self, root):
        out = []

        def dfs(node):
            if node is None:
                out.append("#")
                return
            out.append(str(node.val))
            dfs(node.left)
            dfs(node.right)

        dfs(root)
        return ",".join(out)

    def deserialize(self, data):
        vals = iter(data.split(","))

        def dfs():
            v = next(vals)
            if v == "#":
                return None
            node = TreeNode(int(v))
            node.left = dfs()
            node.right = dfs()
            return node

        return dfs()
```

### 10. Path sums from any node (#437)

```python
def path_sum(root, target):
    count = {0: 1}                    # prefix sums seen on current root -> node path

    def dfs(node, total):
        if node is None:
            return 0
        total += node.val
        ans = count.get(total - target, 0)      # paths ending here with sum == target
        count[total] = count.get(total, 0) + 1
        ans += dfs(node.left, total) + dfs(node.right, total)
        count[total] -= 1             # undo before leaving this branch
        return ans

    return dfs(root, 0)
```

### 11. Iterative in-order traversal (#94)

```python
def inorder_traversal(root):
    res, stk = [], []
    cur = root
    while cur or stk:
        while cur:                  # go as far left as possible
            stk.append(cur)
            cur = cur.left
        cur = stk.pop()             # visit node
        res.append(cur.val)
        cur = cur.right             # move to right subtree
    return res
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 94 | Binary Tree Inorder Traversal | Easy | recursion or stack |
| 100 | Same Tree | Easy | recursive compare |
| 101 | Symmetric Tree | Easy | compare left with right |
| 104 | Maximum Depth of Binary Tree | Easy | DFS |
| 111 | Minimum Depth of Binary Tree | Easy | BFS finds the first leaf |
| 110 | Balanced Binary Tree | Easy | height with early stop |
| 543 | Diameter of Binary Tree | Easy | height + global best |
| 226 | Invert Binary Tree | Easy | swap children |
| 572 | Subtree of Another Tree | Easy | compare at every node |
| 617 | Merge Two Binary Trees | Easy | DFS on both |
| 112 | Path Sum | Easy | DFS with remaining target |
| 257 | Binary Tree Paths | Easy | DFS path building |
| 637 | Average of Levels in Binary Tree | Easy | BFS |
| 700 | Search in a Binary Search Tree | Easy | walk |
| 938 | Range Sum of BST | Easy | prune with bounds |
| 108 | Convert Sorted Array to Binary Search Tree | Easy | middle as root |
| 102 | Binary Tree Level Order Traversal | Medium | BFS |
| 107 | Binary Tree Level Order Traversal II | Medium | BFS, levels reversed |
| 103 | Binary Tree Zigzag Level Order Traversal | Medium | BFS, reverse every other level |
| 199 | Binary Tree Right Side View | Medium | last node of each level |
| 513 | Find Bottom Left Tree Value | Medium | BFS |
| 236 | Lowest Common Ancestor of a Binary Tree | Medium | found on both sides |
| 235 | Lowest Common Ancestor of a Binary Search Tree | Medium | use the BST order |
| 105 | Construct Binary Tree from Preorder and Inorder Traversal | Medium | index map |
| 106 | Construct Binary Tree from Inorder and Postorder Traversal | Medium | same from the back |
| 98 | Validate Binary Search Tree | Medium | bounds |
| 701 | Insert into a Binary Search Tree | Medium | walk |
| 450 | Delete Node in a BST | Medium | in-order successor |
| 230 | Kth Smallest Element in a BST | Medium | in-order counter |
| 173 | Binary Search Tree Iterator | Medium | controlled in-order |
| 538 | Convert BST to Greater Tree | Medium | reverse in-order |
| 96 | Unique Binary Search Trees | Medium | DP |
| 95 | Unique Binary Search Trees II | Medium | build every tree |
| 222 | Count Complete Tree Nodes | Medium | compare heights |
| 114 | Flatten Binary Tree to Linked List | Medium | pre-order, relink |
| 1448 | Count Good Nodes in Binary Tree | Medium | pass the max so far |
| 437 | Path Sum III | Medium | prefix sums on paths |
| 337 | House Robber III | Medium | DP on tree (take or skip) |
| 863 | All Nodes Distance K in Binary Tree | Medium | add parent links, then BFS |
| 124 | Binary Tree Maximum Path Sum | Hard | post-order with best |
| 297 | Serialize and Deserialize Binary Tree | Hard | pre-order with nulls |
| 968 | Binary Tree Cameras | Hard | post-order greedy |

## Pitfalls

- Always check `if root is None` first, or touching `root.val` raises `AttributeError`.
- Validating a BST by checking only direct children misses deeper invalid values in the subtrees.
- Stay consistent on whether height counts edges or nodes (LeetCode depth counts nodes).
- A skewed tree of `10^5` nodes can blow Python's recursion limit, so switch to an iterative traversal on deep trees.
- Using DFS for minimum depth can hit deep branches before finding the shallowest leaf, so BFS is cleaner.
- In the path-sum prefix trick, remember to decrement the prefix count before returning from a node.

## Related notes

- [Graphs](12-graphs.md) for general traversals where cycles require a `visited` set.
- [DP II](14-dp-2d-and-more.md) for DP on trees like House Robber III.
- [Design Problems](22-design-problems.md) for BST Iterator.
