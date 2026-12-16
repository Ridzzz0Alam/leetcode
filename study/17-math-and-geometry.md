# 17. Math & Geometry

> A small toolkit that keeps showing up across problems, covering number theory, modular arithmetic, digit tricks, and 2D geometry.

## Quick summary

- Python integers never overflow, though problems still ask for 32-bit bounds checks or answers modulo `10^9 + 7`.
- Standard tools include `math.gcd`, `math.lcm`, prime sieves, and fast modular exponentiation.
- For digits, `n % 10` reads the last digit, `n //= 10` drops it, and `res = res * 10 + d` appends a digit.
- For geometry, compare squared distances to avoid floats, check rectangle overlap as two 1D interval checks, and represent line slopes with reduced `(dx, dy)` integer pairs.

## Templates

### 1. Number theory

```python
from math import gcd, isqrt

def my_gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def lcm(a, b):
    return a // gcd(a, b) * b

def sieve(n):
    """is_prime[k] for every k in 0..n in O(n log log n)."""
    is_prime = [True] * (n + 1)
    if n >= 0:
        is_prime[0] = False
    if n >= 1:
        is_prime[1] = False
    for p in range(2, isqrt(n) + 1):
        if is_prime[p]:
            for multiple in range(p * p, n + 1, p):
                is_prime[multiple] = False
    return is_prime

def is_prime(n):
    if n < 2:
        return False
    return all(n % p for p in range(2, isqrt(n) + 1))

def mod_pow(base, exp, mod):
    """base ** exp % mod by squaring in O(log exp)."""
    result = 1
    base %= mod
    while exp:
        if exp & 1:
            result = result * base % mod
        base = base * base % mod
        exp >>= 1
    return result
```

### 2. Digits

```python
def reverse_integer(x):
    """#7, reverse digits of a 32-bit integer and return 0 on overflow."""
    sign = -1 if x < 0 else 1
    x = abs(x)
    res = 0
    while x:
        res = res * 10 + x % 10
        x //= 10
    res *= sign
    return res if -(2 ** 31) <= res <= 2 ** 31 - 1 else 0

def is_palindrome_number(x):
    """#9 without converting to a string, reverse half the digits and compare."""
    if x < 0 or (x % 10 == 0 and x != 0):
        return False
    reverted = 0
    while x > reverted:
        reverted = reverted * 10 + x % 10
        x //= 10
    return x == reverted or x == reverted // 10

def add_binary(a, b):
    """#67 binary addition with carry, the string cousin of #2 Add Two Numbers."""
    i, j, carry = len(a) - 1, len(b) - 1, 0
    out = []
    while i >= 0 or j >= 0 or carry:
        total = carry
        if i >= 0:
            total += ord(a[i]) - 48
            i -= 1
        if j >= 0:
            total += ord(b[j]) - 48
            j -= 1
        out.append(str(total % 2))
        carry = total // 2
    return "".join(reversed(out))
```

### 3. Geometry

```python
from math import gcd

def squared_distance(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2

def rectangles_overlap(a, b):
    """Closed axis-aligned rectangles (x1, y1, x2, y2), touching counts as overlap.
    Use < instead of <= when touching must not count."""
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]

def slope_key(p, q):
    """Canonical key for the line through p and q as a reduced direction vector."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    g = gcd(dx, dy)
    if g:
        dx, dy = dx // g, dy // g
    if dx < 0 or (dx == 0 and dy < 0):     # consistent sign for both directions
        dx, dy = -dx, -dy
    return (dx, dy)

def polygon_area(points):
    """Shoelace formula for vertices listed in order around the polygon."""
    n = len(points)
    total = 0
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 9 | Palindrome Number | Easy | half revert |
| 13 | Roman to Integer | Easy | subtract when a smaller symbol precedes a larger one |
| 67 | Add Binary | Easy | carry |
| 69 | Sqrt(x) | Easy | binary search or Newton's method |
| 168 | Excel Sheet Column Title | Easy | base 26 with an offset |
| 171 | Excel Sheet Column Number | Easy | base 26 |
| 202 | Happy Number | Easy | cycle detection on digit sums |
| 268 | Missing Number | Easy | sum formula or XOR |
| 326 | Power of Three | Easy | loop or log |
| 412 | Fizz Buzz | Easy | mod |
| 441 | Arranging Coins | Easy | binary search on the answer |
| 453 | Minimum Moves to Equal Array Elements | Medium | total minus n * min |
| 462 | Minimum Moves to Equal Array Elements II | Medium | the median |
| 463 | Island Perimeter | Easy | count exposed sides |
| 628 | Maximum Product of Three Numbers | Easy | sort, watch two negatives |
| 728 | Self Dividing Numbers | Easy | digit loop |
| 7 | Reverse Integer | Medium | digit reversal + overflow check |
| 12 | Integer to Roman | Medium | value table |
| 50 | Pow(x, n) | Medium | fast power |
| 172 | Factorial Trailing Zeroes | Medium | count factors of 5 |
| 204 | Count Primes | Medium | sieve |
| 223 | Rectangle Area | Medium | overlap of two 1D intervals |
| 365 | Water and Jug Problem | Medium | Bezout, a multiple of gcd(a, b) |
| 836 | Rectangle Overlap | Easy | projections overlap |
| 858 | Mirror Reflection | Medium | gcd of the two sides |
| 976 | Largest Perimeter Triangle | Easy | sort, check a + b > c |
| 1037 | Valid Boomerang | Easy | cross product |
| 1071 | Greatest Common Divisor of Strings | Easy | gcd on strings |
| 1232 | Check If It Is a Straight Line | Easy | cross product |
| 1266 | Minimum Time Visiting All Points | Easy | max(\|dx\|, \|dy\|) |
| 1447 | Simplified Fractions | Medium | gcd |
| 149 | Max Points on a Line | Hard | slope keys |

## Pitfalls

- `//` floors toward negative infinity while `int(x / y)` truncates toward zero, and `%` of a negative number stays non-negative in Python (unlike C and Java).
- When a problem asks for the answer `mod 10^9 + 7`, apply `% mod` after every step so intermediate numbers stay small.
- Avoid float rounding bugs by comparing squared distances instead of square roots, and cross products instead of decimal slopes.
- `gcd(0, 0)` returns `0`, so guard before dividing by `g`.
- Before looping through digits of a negative number, take `abs(x)` first so `% 10` does not behave unexpectedly.

## Related notes

- [Binary Search](07-binary-search.md) for square roots and arranging coins.
- [Bit Manipulation](18-bit-manipulation.md) for powers of two and XOR tricks.
- [Strings](19-strings.md) for Roman numerals and digit strings.
