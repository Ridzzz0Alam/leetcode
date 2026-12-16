# 05. Stack, Queue & Monotonic Stack

> A stack remembers the most recent unfinished item (LIFO). A queue handles items in arrival order (FIFO).

## Quick summary

- **Stack** uses a Python `list` with `append`, `pop`, and `[-1]`. Ideal for nesting (brackets, expressions), undoing, and finding the most recent unmatched item.
- **Queue** uses `collections.deque` with `append` and `popleft`. Ideal for BFS, level-order walks, and arrival-order processing.
- **Monotonic stack** pops elements while the new item breaks sorted order. Every popped element immediately learns its "next greater" or "next smaller" neighbor.
- **Monotonic deque** stays ordered as a window slides, giving the window min or max in O(1).

## Recognize it

- Stack clues include brackets, sequence validation, expression evaluation, nested string decoding, previous/next greater or smaller elements, and histogram rectangles.
- Queue clues include "level by level", "shortest path in an unweighted graph", and "first k in order".
- Monotonic clues include "next greater", "daily temperatures", "stock span", "sum over all subarrays of the minimum", and "max of every window".

## Core concepts

### Stack

```python
stk = []
stk.append(1)          # push
top = stk[-1]          # peek
stk.pop()              # pop (raises IndexError if empty)
if stk:                # not empty
    ...
```

- LIFO means the last thing pushed is the first thing popped.
- Recursion is also a stack, so any recursive DFS can be rewritten with an explicit `list` stack.

### Queue (deque)

```python
from collections import deque

q = deque([1, 2])
q.append(3)             # push at the back
front = q.popleft()     # pop from the front in O(1)
```

- Never use `list.pop(0)` because shifting the remaining elements costs O(n).
- BFS uses a queue. DFS uses a stack or recursion.

### Monotonic stack

Scan left to right. Before pushing the current element, pop every element on top that is "worse" than it.

- For **next greater**, keep a decreasing stack and pop while `top < current`.
- For **next smaller**, keep an increasing stack and pop while `top > current`.

When element `j` is popped by element `i`, `i` is the next greater (or smaller) item for `j`, and the element left underneath `j` on the stack is the previous greater (or smaller) item for `j`. Each index is pushed and popped at most once, so the loop is O(n).

### Monotonic deque

To track the maximum of every sliding window, keep indexes whose values decrease from front to back. Pop smaller items from the back before pushing, and pop from the front when the oldest index leaves the window. The front index always holds the current window max. See [Sliding Window](04-sliding-window.md) for the full template.

## Templates

### 1. Valid parentheses (#20)

```python
def is_valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stk = []
    for ch in s:
        if ch in pairs:
            if not stk or stk.pop() != pairs[ch]:
                return False
        else:
            stk.append(ch)
    return not stk
```

### 2. Evaluate reverse Polish notation (#150)

```python
def eval_rpn(tokens):
    stk = []
    for t in tokens:
        if t in {"+", "-", "*", "/"}:
            b, a = stk.pop(), stk.pop()       # b was pushed last
            if t == "+":
                stk.append(a + b)
            elif t == "-":
                stk.append(a - b)
            elif t == "*":
                stk.append(a * b)
            else:
                stk.append(int(a / b))        # truncate toward zero
        else:
            stk.append(int(t))
    return stk[0]
```

### 3. Daily Temperatures (#739)

```python
def daily_temperatures(temps):
    res = [0] * len(temps)
    stk = []                     # indexes with decreasing temperatures
    for i, t in enumerate(temps):
        while stk and temps[stk[-1]] < t:
            j = stk.pop()
            res[j] = i - j       # today is the first warmer day after j
        stk.append(i)
    return res
```

### 4. Sum of Subarray Minimums (#907)

```python
def sum_subarray_mins(arr):
    mod = 10 ** 9 + 7
    n = len(arr)
    left = [0] * n      # distance to the previous strictly smaller value
    right = [0] * n     # distance to the next smaller-or-equal value
    stk = []
    for i in range(n):
        while stk and arr[stk[-1]] >= arr[i]:
            j = stk.pop()
            right[j] = i - j
        left[i] = i - stk[-1] if stk else i + 1
        stk.append(i)
    while stk:                 # nothing smaller exists to the right
        j = stk.pop()
        right[j] = n - j
    return sum(arr[i] * left[i] * right[i] for i in range(n)) % mod
```

### 5. Largest Rectangle in Histogram (#84)

```python
def largest_rectangle_area(heights):
    stk = []                      # (start index, height), heights increasing
    best = 0
    for i, h in enumerate(heights + [0]):       # sentinel empties the stack
        start = i
        while stk and stk[-1][1] >= h:
            s, hh = stk.pop()
            best = max(best, hh * (i - s))      # bar i is first lower bar on the right
            start = s                           # new bar can extend back to s
        stk.append((start, h))
    return best
```

### 6. Basic Calculator (#224)

```python
def calculate(s):
    res, num, sign = 0, 0, 1
    stk = []
    for ch in s:
        if ch.isdigit():
            num = num * 10 + int(ch)
        elif ch in "+-":
            res += sign * num
            num = 0
            sign = 1 if ch == "+" else -1
        elif ch == "(":
            stk.append((res, sign))      # save the outer expression
            res, sign = 0, 1
        elif ch == ")":
            res += sign * num            # finish the inner expression
            num = 0
            outer, outer_sign = stk.pop()
            res = outer + outer_sign * res
    return res + sign * num
```

### 7. Best DP value over the last k indexes (#1696 Jump Game VI)

```python
from collections import deque

def max_result(nums, k):
    n = len(nums)
    dp = [0] * n                   # dp[i] = best score ending at index i
    dp[0] = nums[0]
    dq = deque([0])                # indexes with decreasing dp values
    for i in range(1, n):
        while dq[0] < i - k:       # drop indexes too far left
            dq.popleft()
        dp[i] = nums[i] + dp[dq[0]]
        while dq and dp[dq[-1]] <= dp[i]:
            dq.pop()
        dq.append(i)
    return dp[-1]
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 20 | Valid Parentheses | Easy | stack |
| 155 | Min Stack | Medium | stack of (value, min so far) |
| 150 | Evaluate Reverse Polish Notation | Medium | stack |
| 224 | Basic Calculator | Hard | stack of saved states |
| 227 | Basic Calculator II | Medium | stack of partial results |
| 71 | Simplify Path | Medium | stack of folder names |
| 32 | Longest Valid Parentheses | Hard | stack of indexes |
| 739 | Daily Temperatures | Medium | monotonic stack |
| 496 | Next Greater Element I | Easy | monotonic stack |
| 503 | Next Greater Element II | Medium | go around the array twice |
| 901 | Online Stock Span | Medium | monotonic stack |
| 84 | Largest Rectangle in Histogram | Hard | monotonic stack |
| 85 | Maximal Rectangle | Hard | histogram for each row |
| 907 | Sum of Subarray Minimums | Medium | previous/next smaller |
| 735 | Asteroid Collision | Medium | stack |
| 946 | Validate Stack Sequences | Medium | simulate |
| 394 | Decode String | Medium | stack of (count, string) |
| 844 | Backspace String Compare | Easy | stack |
| 1047 | Remove All Adjacent Duplicates In String | Easy | stack |
| 921 | Minimum Add to Make Parentheses Valid | Medium | open/closed counters |
| 1249 | Minimum Remove to Make Valid Parentheses | Medium | stack of indexes |
| 856 | Score of Parentheses | Medium | stack |
| 636 | Exclusive Time of Functions | Medium | stack |
| 402 | Remove K Digits | Medium | monotonic stack + greedy |
| 316 | Remove Duplicate Letters | Medium | monotonic stack + greedy |
| 456 | 132 Pattern | Medium | stack from the right |
| 1696 | Jump Game VI | Medium | monotonic deque + DP |

## Pitfalls

- Calling `stk.pop()` on an empty stack crashes, so always check `if stk` first.
- Keep operand order straight when popping for `-` or `/`. `b, a = stk.pop(), stk.pop()`.
- Strict (`<`) vs non-strict (`<=`) comparisons in a monotonic stack matter whenever duplicates exist.
- For "sum of subarray minimums" with duplicates, one side must use a strict comparison and the other a non-strict one so equal elements do not count subarrays twice.
- In histogram problems, append a sentinel height `0` so every remaining bar is popped at the end.
- Seeing a closing bracket when the stack is empty must fail right away.

## Related notes

- [Sliding Window](04-sliding-window.md) for monotonic deque window max/min.
- [Backtracking](11-backtracking.md) where the call stack tracks choices.
- [Trees](08-trees.md) for iterative traversals with a stack and BFS with a queue.
