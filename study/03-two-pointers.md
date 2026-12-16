# 03. Two Pointers

> Keep two indexes and move them in one pass instead of checking every pair with nested loops.

## Quick summary

There are three standard shapes.

1. **Opposite ends** (converging) starts with `l = 0` and `r = n - 1` and moves inward until they meet. This needs a sorted array or a palindrome.
2. **Slow and fast** (same direction) uses `r` to scan every element and `l` to mark the end of the kept prefix. Used for in-place removal, deduplication, and partitioning.
3. **Two sequences** keeps one pointer per array for merging, comparing, or checking subsequences.

## Recognize it

- The input is **sorted**, or you are allowed to sort it.
- "pair", "triplet", "container", "palindrome"
- "in place", "no extra array", "remove duplicates", "move zeroes"
- Opposite-end problems usually look for a pair of elements at different positions.

## Why it works (the invariant)

In Two Sum on a sorted array, if `nums[l] + nums[r] < target`, then `nums[l]` is still too small even when paired with the largest remaining value `nums[r]`. That means `l` can never be part of an answer, so we discard it by doing `l += 1`. Every step permanently rules out one index, so the loop runs at most `n` times. Being able to state "why can I safely discard this element?" is the heart of any two-pointer proof.

## Templates

### 1. Pair with a target in a sorted array (#167)

```python
def two_sum_sorted(numbers, target):
    l, r = 0, len(numbers) - 1
    while l < r:
        s = numbers[l] + numbers[r]
        if s == target:
            return [l + 1, r + 1]           # 1-indexed on LeetCode
        if s < target:
            l += 1                          # need a bigger sum
        else:
            r -= 1                          # need a smaller sum
```

### 2. 3Sum (#15)

```python
def three_sum(nums):
    nums.sort()
    n, res = len(nums), []
    for i in range(n - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue                        # skip duplicate first values
        l, r = i + 1, n - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if s < 0:
                l += 1
            elif s > 0:
                r -= 1
            else:
                res.append([nums[i], nums[l], nums[r]])
                while l < r and nums[l] == nums[l + 1]:
                    l += 1                  # skip duplicate pairs
                while l < r and nums[r] == nums[r - 1]:
                    r -= 1
                l += 1
                r -= 1
    return res
```

### 3. Container With Most Water (#11)

```python
def max_area(height):
    best, l, r = 0, 0, len(height) - 1
    while l < r:
        best = max(best, (r - l) * min(height[l], height[r]))
        if height[l] < height[r]:
            l += 1          # shorter line limits the area, drop it
        else:
            r -= 1
    return best
```

### 4. In-place compaction (#283 Move Zeroes)

```python
def move_zeroes(nums):
    l = 0                                   # everything before l is non-zero
    for r in range(len(nums)):
        if nums[r] != 0:
            nums[l], nums[r] = nums[r], nums[l]
            l += 1
```

### 5. Keep at most two duplicates (#80)

```python
def remove_duplicates(nums):
    if len(nums) <= 2:
        return len(nums)
    l = 2                                   # nums[:l] is the answer so far
    for r in range(2, len(nums)):
        if nums[r] != nums[l - 2]:          # room for one more copy of this value
            nums[l] = nums[r]
            l += 1
    return l                                # LeetCode checks nums[:l]
```

### 6. Sort colors in place (#75)

```python
def sort_colors(nums):
    l, r, i = 0, len(nums) - 1, 0
    while i <= r:
        if nums[i] == 0:
            nums[l], nums[i] = nums[i], nums[l]
            l += 1
            i += 1
        elif nums[i] == 2:
            nums[i], nums[r] = nums[r], nums[i]
            r -= 1          # do not move i since the swapped-in value is unchecked
        else:
            i += 1
```

### 7. Valid palindrome (#125)

```python
def is_palindrome(s):
    l, r = 0, len(s) - 1
    while l < r:
        while l < r and not s[l].isalnum():
            l += 1
        while l < r and not s[r].isalnum():
            r -= 1
        if s[l].lower() != s[r].lower():
            return False
        l += 1
        r -= 1
    return True
```

### 8. Squares of a sorted array (#977)

```python
def sorted_squares(nums):
    res = [0] * len(nums)
    l, r = 0, len(nums) - 1
    for i in range(len(nums) - 1, -1, -1):   # fill from the largest
        if abs(nums[l]) > abs(nums[r]):
            res[i] = nums[l] ** 2
            l += 1
        else:
            res[i] = nums[r] ** 2
            r -= 1
    return res
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 125 | Valid Palindrome | Easy | opposite ends |
| 167 | Two Sum II - Input Array Is Sorted | Medium | opposite ends |
| 15 | 3Sum | Medium | sort, fix one, two pointers |
| 16 | 3Sum Closest | Medium | same, track the closest total |
| 18 | 4Sum | Medium | fix two, two pointers |
| 11 | Container With Most Water | Medium | opposite ends, drop the shorter |
| 42 | Trapping Rain Water | Hard | two pointers with left/right max |
| 75 | Sort Colors | Medium | three-way partition |
| 283 | Move Zeroes | Easy | slow/fast |
| 26 | Remove Duplicates from Sorted Array | Easy | slow/fast |
| 80 | Remove Duplicates from Sorted Array II | Medium | slow/fast with a lag of 2 |
| 88 | Merge Sorted Array | Easy | fill from the back |
| 977 | Squares of a Sorted Array | Easy | two ends |
| 392 | Is Subsequence | Easy | two sequences |
| 680 | Valid Palindrome II | Easy | try skipping each side |
| 633 | Sum of Square Numbers | Medium | two ends on squares |
| 611 | Valid Triangle Number | Medium | sort, fix the largest side |
| 443 | String Compression | Medium | slow/fast |
| 31 | Next Permutation | Medium | scan from the right |

## Pitfalls

- Skipping duplicates in the wrong place in 3Sum. Skip `i` duplicates before the inner loop, and skip `l` and `r` duplicates after recording a valid triple.
- In "drop the shorter line" problems, only move one pointer per step.
- In slow/fast compaction, `nums[:l]` is the result and the tail past `l` is leftover garbage. Do not return a new filtered copy when the problem expects in-place edits.
- If an input is unsorted, check whether sorting it destroys information you need like original indexes or original order.
- After swapping from the right end during a partition, do not advance the scan pointer until you inspect the newly swapped value.

## Related notes

- [Sliding Window](04-sliding-window.md) for two pointers where the subarray between them must satisfy a condition.
- [Linked List](06-linked-list.md) for fast and slow pointers on linked nodes.
