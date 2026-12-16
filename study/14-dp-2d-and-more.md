# 14. Dynamic Programming II (Grids, Strings, Trees, Harder)

> The same DP framework applied when your state needs two indexes, a tree node, or a bitmask.

## Quick summary

- **Grid DP** defines `dp[r][c]` for reaching `(r, c)`, usually from the cell above and the cell to the left.
- **Two sequences** defines `dp[i][j]` for the first `i` chars of `A` and first `j` chars of `B` (LCS, edit distance).
- **Interval DP** defines `dp[i][j]` for subarray `i..j` and fills from shorter ranges to longer ones.
- **Knapsack table** defines `dp[i][c]` as the best value using the first `i` items with capacity `c`.
- **State machine DP** tracks a few named states at each step (like holding or not holding a stock).
- **Tree DP** has `dfs(node)` return a tuple of choices (such as node taken vs node skipped).
- **Bitmask DP** tracks `dp[mask]` over a small set of chosen items.

## Recognize it

- A grid asking for "number of paths", "minimum cost", or "largest square"
- Two strings asking to "find common", "transform", or "match"
- "minimum cost to merge / burst / triangulate" over a range (interval DP)
- Stock trading with fees, cooldowns, or transaction caps (state machine DP)
- `n <= 20` with "visit all" or "assign each" (bitmask DP)

## Templates

### 1. Unique Paths (#62)

```python
def unique_paths(m, n):
    row = [1] * n                     # one way to reach any cell in the first row
    for _ in range(m - 1):
        for c in range(1, n):
            row[c] += row[c - 1]      # from left + from above (old row[c])
    return row[-1]
```

### 2. Minimum Path Sum (#64)

```python
def min_path_sum(grid):
    m, n = len(grid), len(grid[0])
    dp = [[0] * n for _ in range(m)]
    dp[0][0] = grid[0][0]
    for c in range(1, n):             # first row only comes from the left
        dp[0][c] = dp[0][c - 1] + grid[0][c]
    for r in range(1, m):             # first column only comes from above
        dp[r][0] = dp[r - 1][0] + grid[r][0]
    for r in range(1, m):
        for c in range(1, n):
            dp[r][c] = grid[r][c] + min(dp[r - 1][c], dp[r][c - 1])
    return dp[m - 1][n - 1]
```

### 3. Maximal Square (#221)

```python
def maximal_square(matrix):
    best = 0
    prev = [0] * (len(matrix[0]) + 1)      # previous dp row, padded with a 0
    for r in range(len(matrix)):
        cur = [0] * len(prev)
        for c in range(len(matrix[0])):
            if matrix[r][c] == "1":
                cur[c + 1] = min(prev[c], prev[c + 1], cur[c]) + 1
                best = max(best, cur[c + 1])
        prev = cur
    return best * best
```

### 4. Longest Common Subsequence (#1143)

```python
def longest_common_subsequence(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]   # dp[i][j] = LCS of a[:i] and b[:j]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]
```

### 5. Edit Distance (#72)

```python
def min_distance(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i                        # delete i characters of a
    for j in range(n + 1):
        dp[0][j] = j                        # insert j characters
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j],       # delete from a
                                   dp[i][j - 1],       # insert into a
                                   dp[i - 1][j - 1])   # replace
    return dp[m][n]
```

### 6. 0/1 knapsack as a full table (#416)

```python
def subset_sum(nums, target):
    n = len(nums)
    dp = [[False] * (target + 1) for _ in range(n + 1)]   # using first i items
    dp[0][0] = True
    for i in range(1, n + 1):
        for c in range(target + 1):
            dp[i][c] = dp[i - 1][c] or (c >= nums[i - 1] and dp[i - 1][c - nums[i - 1]])
    return dp[n][target]
```

### 7. State machine DP (#714 Stock with Transaction Fee)

```python
def max_profit_with_fee(prices, fee):
    hold = -prices[0]          # best profit holding a stock after day 0
    not_hold = 0               # best profit without a stock
    for p in prices[1:]:
        hold = max(hold, not_hold - p)            # keep holding, or buy today
        not_hold = max(not_hold, hold + p - fee)  # keep waiting, or sell today
    return not_hold
```

### 8. Interval DP (#516 Longest Palindromic Subsequence)

```python
def longest_palindrome_subseq(s):
    n = len(s)
    dp = [[0] * n for _ in range(n)]         # dp[i][j] = answer for s[i..j]
    for i in range(n - 1, -1, -1):           # i descending so dp[i + 1][..] is ready
        dp[i][i] = 1
        for j in range(i + 1, n):
            if s[i] == s[j]:
                dp[i][j] = 2 + dp[i + 1][j - 1]
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
    return dp[0][n - 1]
```

### 9. DP on a tree (#337 House Robber III)

```python
def rob(root):
    def dfs(node):
        """Return (best without taking node, best taking node)."""
        if node is None:
            return 0, 0
        left_free, left_taken = dfs(node.left)
        right_free, right_taken = dfs(node.right)
        taken = node.val + left_free + right_free          # children must be free
        free = max(left_free, left_taken) + max(right_free, right_taken)
        return free, taken

    return max(dfs(root))
```

### 10. Bitmask DP (#698 Partition to K Equal Sum Subsets)

```python
def can_partition_k_subsets(nums, k):
    total = sum(nums)
    if total % k:
        return False
    target = total // k
    n = len(nums)
    dp = [False] * (1 << n)          # dp[mask] = chosen items fit into groups cleanly
    dp[0] = True
    part = [0] * (1 << n)            # sum of the current unfinished group
    for mask in range(1 << n):
        if not dp[mask]:
            continue
        for i in range(n):
            if mask & (1 << i):
                continue
            s = part[mask] + nums[i]
            if s > target:
                continue
            nxt = mask | (1 << i)
            dp[nxt] = True
            part[nxt] = 0 if s == target else s
    return dp[-1]
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 118 | Pascal's Triangle | Easy | each entry is sum of the two above |
| 338 | Counting Bits | Easy | `dp[i] = dp[i >> 1] + (i & 1)` |
| 62 | Unique Paths | Medium | grid |
| 63 | Unique Paths II | Medium | grid with obstacles |
| 64 | Minimum Path Sum | Medium | grid |
| 120 | Triangle | Medium | triangle |
| 5 | Longest Palindromic Substring | Medium | expand around centers or DP |
| 221 | Maximal Square | Medium | min of three neighbors + 1 |
| 72 | Edit Distance | Medium | two strings |
| 583 | Delete Operation for Two Strings | Medium | LCS |
| 712 | Minimum ASCII Delete Sum for Two Strings | Medium | two strings |
| 1143 | Longest Common Subsequence | Medium | two strings |
| 516 | Longest Palindromic Subsequence | Medium | interval DP |
| 1130 | Minimum Cost Tree From Leaf Values | Medium | interval DP |
| 1039 | Minimum Score Triangulation of Polygon | Medium | interval DP |
| 309 | Best Time to Buy and Sell Stock with Cooldown | Medium | state machine |
| 714 | Best Time to Buy and Sell Stock with Transaction Fee | Medium | state machine |
| 877 | Stone Game | Medium | interval DP or greedy |
| 1140 | Stone Game II | Medium | game DP |
| 337 | House Robber III | Medium | DP on trees |
| 698 | Partition to K Equal Sum Subsets | Medium | backtracking or bitmask DP |
| 135 | Candy | Hard | two passes (see Greedy) |
| 123 | Best Time to Buy and Sell Stock III | Hard | state machine |
| 188 | Best Time to Buy and Sell Stock IV | Hard | state machine |
| 312 | Burst Balloons | Hard | interval DP |
| 2088 | Count Fertile Pyramids in a Land | Hard | DP on a grid (solved) |
| 847 | Shortest Path Visiting All Nodes | Hard | BFS over (mask, node) |
| 1879 | Minimum XOR Sum of Two Arrays | Hard | bitmask DP |

## Pitfalls

- Index shift in two-string DP. `dp[i][j]` looks at `a[i - 1]` and `b[j - 1]` because row 0 and column 0 represent empty prefixes.
- In interval DP, `dp[i + 1][j - 1]` must already be computed before `dp[i][j]`, so iterate by interval length or run `i` downward and `j` upward.
- Overwriting a rolling row too early breaks 0/1 knapsack, which needs the previous row (or a backwards 1D loop).
- Binary matrices on LeetCode often contain string characters `"0"` and `"1"`, not integers.
- In tree DP, returning one number per node is often not enough, so return a tuple of choices instead.

## Related notes

- [DP I](13-dp-1d.md) for the core DP framework, knapsack, and LIS.
- [Trees](08-trees.md) for recursive DFS.
- [Matrices](02-matrices.md) for grid traversal and 2D prefix sums.
