# 10. Tries (Prefix Trees)

> A tree where each edge holds a character and each path from the root spells a prefix. Insert, search, and prefix checks all take O(L) for a word of length L, regardless of how many words are stored.

## Quick summary

- Each node stores a `dict` of `char -> child node` and a boolean `is_word`.
- Insert walks down character by character, creating missing children, then sets `is_word = True` on the final node.
- Search walks the path and checks `is_word` at the end. `startsWith` only checks that the walk finishes.
- Use a trie when many words share prefixes, when you need prefix queries, or when matching a whole dictionary against a grid or stream.

## Recognize it

- "implement a trie / prefix tree", "startsWith"
- "autocomplete", "all words with a given prefix", "replace words by their shortest root"
- Matching a **dictionary** of words against text (a board, stream, or sentence)
- Bitwise trie for "maximum XOR of two numbers"

## Core concepts

- Think of a trie as a state machine for prefixes. Being at a node means the characters read so far form a prefix of at least one stored word.
- A plain `set` of words also handles exact lookups in O(L). A trie only earns its keep for prefix queries, ordered walks, or matching many words together.
- Memory is O(total characters) in the worst case. Using a `dict` for children handles any alphabet cleanly (lowercase letters, digits, or bits `0` and `1`).
- Pruning dead leaf branches speeds up board searches like Word Search II dramatically.
- In a bitwise trie, insert numbers bit by bit from the most significant bit down. To maximize XOR, walk toward the **opposite** bit whenever it exists.

## Templates

### 1. Trie (#208)

```python
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_word = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_word = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and node.is_word

    def startsWith(self, prefix):
        return self._walk(prefix) is not None
```

### 2. Wildcard search (#211 Design Add and Search Words)

```python
class WordDictionary:
    def __init__(self):
        self.root = TrieNode()

    def addWord(self, word):
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True

    def search(self, word):
        def dfs(node, i):
            if node is None:
                return False
            if i == len(word):
                return node.is_word
            ch = word[i]
            if ch == ".":
                return any(dfs(child, i + 1) for child in node.children.values())
            return dfs(node.children.get(ch), i + 1)

        return dfs(self.root, 0)
```

### 3. Search a board for many words at once (#212 Word Search II)

```python
def find_words(board, words):
    trie = Trie()
    for w in words:
        trie.insert(w)
    R, C = len(board), len(board[0])
    res = []

    def dfs(r, c, node, prefix):
        ch = board[r][c]
        node = node.children.get(ch)
        if node is None:
            return                             # no word continues with this cell
        prefix += ch
        if node.is_word:
            res.append(prefix)
            node.is_word = False               # avoid reporting the same word twice
        board[r][c] = "#"                      # mark visited
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] != "#":
                dfs(nr, nc, node, prefix)
        board[r][c] = ch                       # un-mark

    for r in range(R):
        for c in range(C):
            dfs(r, c, trie.root, "")
    return res
```

### 4. Replace words by their shortest root (#648)

```python
def replace_words(dictionary, sentence):
    trie = Trie()
    for root in dictionary:
        trie.insert(root)
    out = []
    for word in sentence.split():
        node = trie.root
        prefix = ""
        for ch in word:
            prefix += ch
            node = node.children.get(ch)
            if node is None:
                break
            if node.is_word:
                break                          # shortest root found
        out.append(prefix if node is not None and node.is_word else word)
    return " ".join(out)
```

### 5. Maximum XOR of two numbers with a bitwise trie (#421)

```python
def find_maximum_xor(nums):
    root = {}
    high = max(nums).bit_length()
    for x in nums:                             # insert every number bit by bit
        node = root
        for bit in range(high - 1, -1, -1):
            node = node.setdefault((x >> bit) & 1, {})

    best = 0
    for x in nums:                             # follow opposite bits where possible
        node, partner_xor = root, 0
        for bit in range(high - 1, -1, -1):
            b = (x >> bit) & 1
            if 1 - b in node:                  # opposite bit exists, XOR gets a 1
                partner_xor = (partner_xor << 1) | 1
                node = node[1 - b]
            else:
                partner_xor <<= 1
                node = node[b]
        best = max(best, partner_xor)
    return best
```

The same problem can also be solved without a trie using prefix sets.

```python
def find_maximum_xor_sets(nums):
    ans = 0
    for bit in range(max(nums).bit_length() - 1, -1, -1):
        ans <<= 1
        prefixes = {x >> bit for x in nums}      # top bits of every number
        candidate = ans | 1                      # try setting this bit to 1
        if any((candidate ^ p) in prefixes for p in prefixes):
            ans = candidate                      # two prefixes differ at this bit
    return ans
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 14 | Longest Common Prefix | Easy | no trie needed, though a trie explains the idea |
| 208 | Implement Trie (Prefix Tree) | Medium | dict of children |
| 211 | Design Add and Search Words Data Structure | Medium | DFS on `.` |
| 648 | Replace Words | Medium | shortest root |
| 676 | Implement Magic Dictionary | Medium | search allowing one changed character |
| 720 | Longest Word in Dictionary | Medium | every prefix must be a word |
| 677 | Map Sum Pairs | Medium | keep a running sum on each node |
| 421 | Maximum XOR of Two Numbers in an Array | Medium | bitwise trie |
| 212 | Word Search II | Hard | trie + DFS on the board |
| 1032 | Stream of Characters | Hard | trie built from reversed words |
| 745 | Prefix and Suffix Search | Hard | trie over `suffix#word` |
| 139 | Word Break | Medium | trie possible, DP is simpler |

## Pitfalls

- `search` must check `node.is_word`, not just that the walk finished, because a prefix is not automatically a full word.
- In board search, always restore `board[r][c]` when backtracking and clear `node.is_word = False` so duplicates are not added twice.
- `node.children.get(ch)` returns `None` for a missing child, so check for `None` before reading `.is_word`.
- When you have only a few words and no prefix queries, a `set` or sorted list is simpler and just as fast.

## Related notes

- [Trees](08-trees.md) since a trie is a k-ary tree.
- [Backtracking](11-backtracking.md) for single-word Word Search (#79).
- [Design Problems](22-design-problems.md) for class-design patterns.
