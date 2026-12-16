# 19. Strings

> A string is an immutable sequence of characters. Most string problems are array problems on a small alphabet, plus a handful of string-matching tools.

## Quick summary

- Indexing and slicing work just like lists (`s[i]`, `s[i:j]`, `s[::-1]`).
- When building a string piece by piece, append parts to a list and finish with `"".join(parts)`.
- Clean or normalize inputs early if allowed using `lower()`, `strip()`, or filtering to letters and digits.
- Group strings by content with a canonical key such as sorted characters, a `Counter`, or a 26-slot count tuple.
- For substring search, `find` and `in` handle small inputs, while rolling hash (Rabin-Karp) and the prefix function (KMP) guarantee fast matching on large ones.

## Core concepts

```python
s = "Hello, World"
len(s), s[0], s[-1]                     # 12, 'H', 'd'
s.lower(), s.upper()
s.strip(), s.lstrip(), s.rstrip()       # remove surrounding whitespace
s.split(",")                            # ['Hello', ' World']
"-".join(["a", "b"])                    # 'a-b'
s.replace("l", "L")
s.startswith("He"), s.endswith("d")     # True, True
s.find("o"), s.find("z")                # 4, -1 (find returns -1, index raises)
s.count("l")                            # 3
"a1".isalnum(), "ab".isalpha(), "12".isdigit()
"abc" < "abd"                           # True (lexicographic order)
ord("a"), chr(98)                       # 97, 'b'
sorted("cba")                           # ['a', 'b', 'c']
```

### Alphabet tricks

- Convert a lowercase letter to `0..25` with `ord(ch) - ord("a")`.
- Build an anagram key with `"".join(sorted(w))` or a 26-element count tuple.
- Pack a set of letters into a bitmask with `mask |= 1 << (ord(ch) - 97)` (#784, #1239).
- Test whether `s` is made of repeated blocks (#459) with `(s + s).find(s, 1) < len(s)`.

## Templates

### 1. First unique character (#387)

```python
from collections import Counter

def first_uniq_char(s):
    count = Counter(s)
    for i, ch in enumerate(s):
        if count[ch] == 1:
            return i
    return -1
```

### 2. Longest palindromic substring (#5)

```python
def longest_palindrome(s):
    start = end = 0
    for i in range(len(s)):
        for l, r in ((i, i), (i, i + 1)):          # odd and even centers
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1
                r += 1
            if r - l - 1 > end - start:            # s[l + 1:r] is the palindrome
                start, end = l + 1, r
    return s[start:end]
```

### 3. Reverse words (#151)

```python
def reverse_words(s):
    return " ".join(reversed(s.split()))          # split() collapses extra whitespace
```

### 4. Isomorphic strings (#205)

```python
def is_isomorphic(a, b):
    if len(a) != len(b):
        return False
    ab, ba = {}, {}
    for x, y in zip(a, b):
        if ab.setdefault(x, y) != y or ba.setdefault(y, x) != x:
            return False
    return True
```

### 5. Rolling hash with Rabin-Karp

```python
def rabin_karp(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []
    base, mod = 256, (1 << 31) - 1
    p_hash = t_hash = 0
    for i in range(m):
        p_hash = (p_hash * base + ord(pattern[i])) % mod
        t_hash = (t_hash * base + ord(text[i])) % mod
    high = pow(base, m - 1, mod)              # weight of the leading character
    res = []
    for i in range(n - m + 1):
        if p_hash == t_hash and text[i:i + m] == pattern:   # verify on match
            res.append(i)
        if i + m < n:                          # drop text[i], add text[i + m]
            t_hash = (t_hash - ord(text[i]) * high) % mod
            t_hash = (t_hash * base + ord(text[i + m])) % mod
    return res
```

### 6. KMP prefix function and search

```python
def prefix_function(s):
    """pi[i] = length of longest proper prefix of s[:i + 1] that is also a suffix."""
    pi = [0] * len(s)
    for i in range(1, len(s)):
        j = pi[i - 1]
        while j and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            j += 1
        pi[i] = j
    return pi

def kmp_search(text, pattern):
    """Start indexes of every occurrence of pattern in text in O(n + m)."""
    if not pattern:
        return []
    m = len(pattern)
    pi = prefix_function(pattern + "#" + text)   # '#' never occurs in inputs
    return [i - 2 * m for i in range(m + 1, len(pi)) if pi[i] == m]
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 14 | Longest Common Prefix | Easy | compare column by column |
| 28 | Find the Index of the First Occurrence in a String | Easy | `find`, or KMP |
| 58 | Length of Last Word | Easy | `strip` then `find` |
| 125 | Valid Palindrome | Easy | two pointers |
| 205 | Isomorphic Strings | Easy | two maps |
| 242 | Valid Anagram | Easy | Counter |
| 290 | Word Pattern | Easy | two maps |
| 344 | Reverse String | Easy | two pointers |
| 383 | Ransom Note | Easy | Counter |
| 387 | First Unique Character in a String | Easy | Counter |
| 459 | Repeated Substring Pattern | Easy | `(s + s).find(s, 1) < len(s)` |
| 6 | Zigzag Conversion | Medium | walk the rows |
| 8 | String to Integer (atoi) | Medium | careful parsing |
| 49 | Group Anagrams | Medium | canonical key |
| 71 | Simplify Path | Medium | stack |
| 151 | Reverse Words in a String | Medium | split / join |
| 394 | Decode String | Medium | stack |
| 443 | String Compression | Medium | two pointers |
| 5 | Longest Palindromic Substring | Medium | expand around centers |
| 3 | Longest Substring Without Repeating Characters | Medium | sliding window |
| 139 | Word Break | Medium | DP |
| 72 | Edit Distance | Medium | DP |
| 1143 | Longest Common Subsequence | Medium | DP |
| 516 | Longest Palindromic Subsequence | Medium | DP |
| 76 | Minimum Window Substring | Hard | sliding window |
| 214 | Shortest Palindrome | Hard | prefix function |
| 761 | Special Binary String | Hard | recursion |

## Pitfalls

- Strings are immutable, so `s[i] = "x"` raises `TypeError`. Collect characters in a list and join at the end.
- `s.split()` splits on any run of whitespace and drops empty strings, whereas `s.split(" ")` keeps empty strings between consecutive spaces.
- Always check whether case and punctuation matter in palindrome or anagram problems.
- Remember that `s[i:j]` excludes index `j` and has length `j - i` (so `s[i:i + m]` has length `m`).
- Comparing floats formed by ratios of string lengths can suffer rounding errors, so use integer cross-multiplication instead.

## Related notes

- [Arrays & Hashing](01-arrays-and-hashing.md) for counting and grouping.
- [Sliding Window](04-sliding-window.md) and [Two Pointers](03-two-pointers.md) for substring problems.
- [Tries](10-tries.md) for matching many words at once.
