# 15. Greedy

> Take the choice that looks best **right now** and never look back. Greedy only works when that locally best choice is guaranteed to stay part of an optimal solution.

## Quick summary

- Greedy usually comes down to sorting the input in the right order and scanning once while checking a simple rule.
- It runs faster than DP (often O(n log n) for the sort), though it takes a short proof to be sure it is safe.
- Most greedy proofs use either an **exchange argument** (swapping an arbitrary choice for the greedy one never hurts) or a **bound** (no solution can beat X, and the greedy reaches X).
- Whenever the greedy rule feels shaky or hard to prove, suspect DP or test it against brute force with `lc test --stress`.

## Recognize it

- "maximum number of ...", "minimum number of ...", "as early as possible", "how far can you get"
- Sorting the items immediately suggests a natural processing order.
- Decisions only ever compare neighbors or maintain a single running bound.

## Templates

### 1. Most non-overlapping intervals (#435)

```python
def erase_overlap_intervals(intervals):
    intervals.sort(key=lambda iv: iv[1])       # earliest end first
    kept = 0
    end = float("-inf")
    for s, e in intervals:
        if s >= end:                            # compatible, keep it
            kept += 1
            end = e
    return len(intervals) - kept
```

### 2. Jump Game (#55)

```python
def can_jump(nums):
    farthest = 0
    for i, x in enumerate(nums):
        if i > farthest:                        # index i is unreachable
            return False
        farthest = max(farthest, i + x)
    return True
```

### 3. Jump Game II (#45)

```python
def jump(nums):
    jumps = cur_end = farthest = 0
    for i in range(len(nums) - 1):              # last index never needs a jump
        farthest = max(farthest, i + nums[i])
        if i == cur_end:                        # must jump before going further
            jumps += 1
            cur_end = farthest
    return jumps
```

### 4. Gas Station (#134)

```python
def can_complete_circuit(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    tank, start = 0, 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:                    # no start between old start and i can work
            start = i + 1
            tank = 0
    return start
```

### 5. Hand of Straights (#846)

```python
from collections import Counter

def is_n_straight_hand(hand, group_size):
    if len(hand) % group_size:
        return False
    count = Counter(hand)
    for x in sorted(count):
        if count[x] == 0:
            continue                    # already used by earlier groups
        need = count[x]                 # this many groups must start at x
        for k in range(group_size):
            if count[x + k] < need:
                return False
            count[x + k] -= need
    return True
```

### 6. Fewest arrows for balloons (#452)

```python
def find_min_arrows(points):
    if not points:
        return 0
    points.sort(key=lambda p: p[1])
    arrows = 1
    end = points[0][1]
    for s, e in points[1:]:
        if s > end:                     # starts after the current group's earliest end
            arrows += 1
            end = e
    return arrows
```

### 7. Smallest number after removing k digits (#402)

```python
def remove_kdigits(num, k):
    stk = []
    for d in num:
        while k and stk and stk[-1] > d:
            stk.pop()                   # bigger digit in front, drop it
            k -= 1
        stk.append(d)
    stk = stk[:len(stk) - k] if k else stk   # still have removals left, trim tail
    return "".join(stk).lstrip("0") or "0"
```

### 8. Partition Labels (#763)

```python
def partition_labels(s):
    last = {ch: i for i, ch in enumerate(s)}
    res = []
    start = end = 0
    for i, ch in enumerate(s):
        end = max(end, last[ch])
        if i == end:                    # all chars in s[start:end + 1] stay inside it
            res.append(end - start + 1)
            start = i + 1
    return res
```

### 9. Two City Scheduling (#1029)

```python
def two_city_sched_cost(costs):
    costs.sort(key=lambda c: c[0] - c[1])       # biggest saving for city A first
    n = len(costs) // 2
    return sum(a for a, b in costs[:n]) + sum(b for a, b in costs[n:])
```

### 10. Candy (#135)

```python
def candy(ratings):
    n = len(ratings)
    c = [1] * n
    for i in range(1, n):
        if ratings[i] > ratings[i - 1]:
            c[i] = c[i - 1] + 1              # left-to-right pass
    for i in range(n - 2, -1, -1):
        if ratings[i] > ratings[i + 1]:
            c[i] = max(c[i], c[i + 1] + 1)   # right-to-left pass
    return sum(c)
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 605 | Can Place Flowers | Easy | scan with empty plots |
| 121 | Best Time to Buy and Sell Stock | Easy | keep the minimum price |
| 122 | Best Time to Buy and Sell Stock II | Medium | take every rise |
| 1005 | Maximize Sum Of Array After K Negations | Easy | flip the smallest values |
| 55 | Jump Game | Medium | farthest reachable index |
| 45 | Jump Game II | Medium | jump at the end of the current range |
| 134 | Gas Station | Medium | total gas, then restart after a failure |
| 435 | Non-overlapping Intervals | Medium | earliest end first |
| 452 | Minimum Number of Arrows to Burst Balloons | Medium | same idea |
| 665 | Non-decreasing Array | Medium | fix the one allowed dip |
| 678 | Valid Parenthesis String | Medium | track min/max open counts |
| 763 | Partition Labels | Medium | last occurrence of each char |
| 402 | Remove K Digits | Medium | greedy + monotonic stack |
| 316 | Remove Duplicate Letters | Medium | greedy + monotonic stack |
| 846 | Hand of Straights | Medium | group consecutive values |
| 881 | Boats to Save People | Medium | pair the lightest with the heaviest |
| 1029 | Two City Scheduling | Medium | sort by the saving |
| 621 | Task Scheduler | Medium | most frequent task first |
| 135 | Candy | Hard | left pass then right pass |

## Pitfalls

- Greedy rules can look right and still fail. For coins `[1, 3, 4]` and amount `6`, taking the largest coin gives `4 + 1 + 1` (3 coins) instead of `3 + 3` (2 coins).
- Sorting by the wrong field, such as sorting by start time instead of end time when maximizing non-overlapping intervals.
- Watch ties when sorting, and include a second key when order matters.
- Many greedy problems are rated Hard because proving the rule is tricky even though the code is short.
- Whenever you doubt a greedy rule, stress test it against a slow brute force with `lc test --stress`.

## Related notes

- [Intervals](16-intervals.md) for interval sorting and sweep line problems.
- [DP I](13-dp-1d.md) when greedy fails and you need DP.
- [Stack & Queue](05-stack-and-queue.md) for greedy choices with a monotonic stack.
