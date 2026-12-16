# 11. Backtracking

> Build a solution one choice at a time and undo the last choice whenever a branch finishes or hits a dead end (choose, explore, un-choose).

## Quick summary

- Backtracking is DFS over partial choices. Use it when you have to **list** all subsets, permutations, combinations, partitions, or paths.
- Every backtracking function has three parts, the current `path`, the remaining `choices`, and the base condition (`len(path) == target` or `index == n`).
- Undo every change after exploring (`path.pop()`, unmark the cell, reset `used[i]`) so sibling branches start clean.
- Prune early as soon as a partial path cannot possibly work (sum already exceeds target, cell already visited, duplicate value at the same depth).
- Time is exponential (`2^n` for subsets, `n!` for permutations), which is why constraints on these problems are small.

## Recognize it

- "return **all** ...", "list all", "all possible ways", with no greedy or DP shortcut
- Subsets, permutations, combinations, string partitions, N-Queens, Sudoku solver, Word Search on a grid, Generate Parentheses

## Core concepts

### The universal shape

```python
def backtrack(path, choices):
    if done(path):
        results.append(path[:])      # copy because path keeps changing
        return
    for choice in choices:
        if not valid(choice):
            continue                 # prune
        path.append(choice)          # choose
        backtrack(path, next_choices(choices, choice))
        path.pop()                   # un-choose
```

### The three classic families

- **Subsets (#78)** either take or skip each element. At index `i`, branch once skipping it and once taking it.
- **Combinations (#77, #39)** ignore order. Only move forward (`start = i + 1`, or `i` if reuse is allowed) so `[1, 2]` and `[2, 1]` are never both generated.
- **Permutations (#46)** care about order. Keep a `used` boolean list and try every unused element at each step.

### Duplicates in the input (#40, #47, #90)

Sort the array first, then skip a value if the same value was already tried **at the same recursion depth** (`if i > start and nums[i] == nums[i - 1]: continue`).

## Templates

### 1. Subsets (#78)

```python
def subsets(nums):
    res, path = [], []

    def dfs(i):
        if i == len(nums):
            res.append(path[:])
            return
        dfs(i + 1)                 # skip nums[i]
        path.append(nums[i])       # take nums[i]
        dfs(i + 1)
        path.pop()

    dfs(0)
    return res
```

### 2. Combinations that sum to a target (#39 Combination Sum)

```python
def combination_sum(candidates, target):
    candidates.sort()
    res, path = [], []

    def dfs(start, remaining):
        if remaining == 0:
            res.append(path[:])
            return
        for i in range(start, len(candidates)):
            c = candidates[i]
            if c > remaining:
                break                            # sorted, no later value can fit
            path.append(c)
            dfs(i, remaining - c)                # i (not i + 1) allows reuse
            path.pop()

    dfs(0, target)
    return res
```

### 3. Permutations (#46)

```python
def permute(nums):
    res, path = [], []
    used = [False] * len(nums)

    def dfs():
        if len(path) == len(nums):
            res.append(path[:])
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            used[i] = True
            path.append(nums[i])
            dfs()
            path.pop()
            used[i] = False

    dfs()
    return res
```

### 4. Permutations with duplicates (#47)

```python
def permute_unique(nums):
    nums.sort()
    res, path = [], []
    used = [False] * len(nums)

    def dfs():
        if len(path) == len(nums):
            res.append(path[:])
            return
        for i in range(len(nums)):
            if used[i] or (i > 0 and nums[i] == nums[i - 1] and not used[i - 1]):
                continue            # same value at this depth, skip it
            used[i] = True
            path.append(nums[i])
            dfs()
            path.pop()
            used[i] = False

    dfs()
    return res
```

### 5. Palindrome partitioning (#131)

```python
def partition(s):
    res, path = [], []

    def is_pal(i, j):
        while i < j:
            if s[i] != s[j]:
                return False
            i += 1
            j -= 1
        return True

    def dfs(start):
        if start == len(s):
            res.append(path[:])
            return
        for end in range(start, len(s)):
            if is_pal(start, end):
                path.append(s[start:end + 1])
                dfs(end + 1)
                path.pop()

    dfs(0)
    return res
```

### 6. Word Search on a board (#79)

```python
def exist(board, word):
    R, C = len(board), len(board[0])

    def dfs(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < R and 0 <= c < C) or board[r][c] != word[i]:
            return False
        board[r][c] = "#"                           # mark visited
        found = any(dfs(r + dr, c + dc, i + 1) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        board[r][c] = word[i]                       # un-mark
        return found

    return any(dfs(r, c, 0) for r in range(R) for c in range(C))
```

### 7. N-Queens (#51)

```python
def solve_n_queens(n):
    cols, diag1, diag2 = set(), set(), set()      # columns, r - c, r + c
    board, res = [], []

    def dfs(r):
        if r == n:
            res.append(["." * c + "Q" + "." * (n - c - 1) for c in board])
            return
        for c in range(n):
            if c in cols or (r - c) in diag1 or (r + c) in diag2:
                continue
            cols.add(c)
            diag1.add(r - c)
            diag2.add(r + c)
            board.append(c)
            dfs(r + 1)
            board.pop()
            diag2.remove(r + c)
            diag1.remove(r - c)
            cols.remove(c)

    dfs(0)
    return res
```

### 8. Generate Parentheses (#22)

```python
def generate_parenthesis(n):
    res, path = [], []

    def dfs(open_count, close_count):
        if open_count == close_count == n:
            res.append("".join(path))
            return
        if open_count < n:
            path.append("(")
            dfs(open_count + 1, close_count)
            path.pop()
        if close_count < open_count:
            path.append(")")
            dfs(open_count, close_count + 1)
            path.pop()

    dfs(0, 0)
    return res
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 78 | Subsets | Medium | take / skip |
| 90 | Subsets II | Medium | sort + skip duplicates |
| 46 | Permutations | Medium | used array |
| 47 | Permutations II | Medium | sort + skip duplicates |
| 77 | Combinations | Medium | start index |
| 39 | Combination Sum | Medium | reuse allowed |
| 40 | Combination Sum II | Medium | each value once, with duplicates |
| 17 | Letter Combinations of a Phone Number | Medium | one choice per digit |
| 22 | Generate Parentheses | Medium | counters as state |
| 79 | Word Search | Medium | board DFS + mark |
| 131 | Palindrome Partitioning | Medium | try every cut |
| 93 | Restore IP Addresses | Medium | take 1 to 3 digits at a time |
| 491 | Non-decreasing Subsequences | Medium | no sorting, a set per level to skip duplicates |
| 784 | Letter Case Permutation | Medium | branch on every letter |
| 89 | Gray Code | Medium | build the next size from the previous one |
| 51 | N-Queens | Hard | column and diagonal sets |
| 52 | N-Queens II | Hard | same, count only |
| 37 | Sudoku Solver | Hard | try every digit in each empty cell |
| 126 | Word Ladder II | Hard | BFS + building paths |

## Pitfalls

- Appending `path` instead of `path[:]` makes every answer point to the same list, which ends up empty at the end.
- Forgetting to undo a choice (`path.pop()`, unmarking a cell, or setting `used[i] = False`) corrupts sibling branches.
- Confusing combinations and permutations. Combinations advance a `start` index, while permutations loop from `0` with a `used` array.
- For duplicates, sort first and only skip duplicates at the same recursion level (`i > start`).
- Returning too late wastes time, so stop immediately when the remaining sum goes negative.
- Leaving a board cell marked `"#"` after returning causes later start cells to see a damaged board.

## Related notes

- [Graphs](12-graphs.md) since graph DFS keeps a permanent `visited` set while backtracking unmarks so paths can revisit.
- [Stack & Queue](05-stack-and-queue.md) for how recursion uses the call stack.
- [Tries](10-tries.md) for Word Search II.
