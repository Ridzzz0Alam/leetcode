# 18. Bit Manipulation

> Work directly on the binary bits of integers. It is fast, uses almost no memory, and unlocks compact state masks.

## Quick summary

- Read bit `i` with `(x >> i) & 1`, set it with `x | (1 << i)`, clear it with `x & ~(1 << i)`, and toggle it with `x ^ (1 << i)`.
- `x & -x` isolates the lowest set bit, and `x & (x - 1)` clears the lowest set bit.
- XOR cancels identical pairs (`a ^ a = 0`) regardless of order.
- An integer bitmask can represent any small subset, using one bit per item.

## Operators

```python
x = 0b1010          # 10
x & 0b1100          # 0b1000  both bits set
x | 0b0101          # 0b1111  either bit set
x ^ 0b1111          # 0b0101  exactly one set (also flips bits)
x << 2              # 40      multiply by 4
x >> 1              # 5       divide by 2, rounding down
~x                  # -11     flips every bit (two's complement: -x - 1)
```

| Need | Expression |
|---|---|
| check bit i | `(x >> i) & 1` |
| set bit i | `x | (1 << i)` |
| clear bit i | `x & ~(1 << i)` |
| toggle bit i | `x ^ (1 << i)` |
| lowest set bit only | `x & -x` |
| remove the lowest set bit | `x & (x - 1)` |
| is x a power of two | `x > 0 and x & (x - 1) == 0` |
| number of set bits | `x.bit_count()` (Python 3.10+, supported on LeetCode) |

## Templates

### 1. Single Number (#136)

```python
def single_number(nums):
    res = 0
    for x in nums:       # pairs cancel, leaving the single value
        res ^= x
    return res
```

### 2. Number of 1 Bits (#191)

```python
def hamming_weight(n):
    count = 0
    while n:
        n &= n - 1       # clear the lowest set bit
        count += 1
    return count
```

### 3. Missing Number (#268)

```python
def missing_number(nums):
    n = len(nums)        # values 0..n are present except one
    res = n
    for i, x in enumerate(nums):
        res ^= i ^ x
    return res
```

### 4. Counting Bits (#338)

```python
def count_bits(n):
    dp = [0] * (n + 1)                  # dp[i] = set bits of i
    for i in range(1, n + 1):
        dp[i] = dp[i >> 1] + (i & 1)    # i // 2 plus the lowest bit
    return dp
```

### 5. Sum of two integers without `+` or `-` (#371)

```python
def get_sum(a, b):
    mask = 0xFFFFFFFF                   # 32-bit arithmetic
    while b:
        carry = (a & b) << 1            # bit positions that produce a carry
        a = (a ^ b) & mask              # sum without carries
        b = carry & mask
    if a >> 31:                         # negative in 32-bit two's complement
        return ~(a ^ mask)
    return a
```

### 6. Subsets via bitmask (#78)

```python
def subsets(nums):
    n = len(nums)
    return [[nums[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]
```

### 7. Two values that appear once (#260 Single Number III)

```python
def single_number_3(nums):
    xor = 0
    for x in nums:
        xor ^= x                        # xor of the two unique values
    low = xor & -xor                    # a bit where the two values differ
    a = 0
    for x in nums:
        if x & low:                     # this group holds only one of them
            a ^= x
    return [a, xor ^ a]
```

### 8. Bitwise AND of a range (#201)

```python
def range_bitwise_and(left, right):
    shift = 0
    while left != right:                # strip bits until only common prefix remains
        left >>= 1
        right >>= 1
        shift += 1
    return left << shift
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 136 | Single Number | Easy | XOR |
| 190 | Reverse Bits | Easy | shift in, shift out |
| 191 | Number of 1 Bits | Easy | `n & (n - 1)` |
| 231 | Power of Two | Easy | `n & (n - 1) == 0` |
| 268 | Missing Number | Easy | XOR |
| 338 | Counting Bits | Easy | DP on `i >> 1` |
| 401 | Binary Watch | Easy | enumerate hours and minutes |
| 693 | Binary Number with Alternating Bits | Easy | `n ^ (n >> 1)` is all ones |
| 762 | Prime Number of Set Bits in Binary Representation | Easy | bit count + small primes |
| 868 | Binary Gap | Easy | distance between set bits |
| 1342 | Number of Steps to Reduce a Number to Zero | Easy | `n & 1`, `n >> 1` |
| 1486 | XOR Operation in an Array | Easy | XOR |
| 137 | Single Number II | Medium | bit counts modulo 3 |
| 260 | Single Number III | Medium | split on a differing bit |
| 371 | Sum of Two Integers | Medium | XOR for the sum, AND for the carry |
| 898 | Bitwise ORs of Subarrays | Medium | keep the set of OR values ending here |
| 1239 | Maximum Length of a Concatenated String with Unique Characters | Medium | strings as bitmasks |
| 1318 | Minimum Flips to Make a OR b Equal to c | Medium | count bits per position |
| 1863 | Sum of All Subset XOR Totals | Medium | each bit's contribution |
| 201 | Bitwise AND of Numbers Range | Medium | common prefix of the ends |
| 477 | Total Hamming Distance | Medium | count ones per bit |
| 421 | Maximum XOR of Two Numbers in an Array | Medium | bitwise trie (see Tries) |
| 1879 | Minimum XOR Sum of Two Arrays | Hard | bitmask DP |

## Pitfalls

- Python integers have arbitrary precision, and negative numbers behave as if they have infinitely many leading 1s. "Highest bit" tricks assume non-negative numbers.
- 32-bit two's complement rules only matter when the problem explicitly specifies 32-bit signed integers (#190, #371).
- `x & (x - 1) == 0` is also true for `x == 0`, so always require `x > 0` when testing powers of two.
- Left shifts never overflow in Python (`1 << 100` works fine), so code ported from C/Java that expects 32-bit wraparound needs `& 0xFFFFFFFF`.
- `bin(-x)` gives `-0b...`, so mask with `& 0xFFFFFFFF` when inspecting unsigned 32-bit patterns.

## Related notes

- [Math & Geometry](17-math-and-geometry.md) for powers of two and three.
- [Backtracking](11-backtracking.md) for generating subsets recursively instead of with masks.
- [DP II](14-dp-2d-and-more.md) for bitmask DP.
