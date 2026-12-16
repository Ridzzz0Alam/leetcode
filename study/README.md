# DSA Study Notes

These notes help you re-learn a topic whenever a problem needs it. Each file covers one topic with the core idea, how to spot it, Python templates, classic problems, and common mistakes.

All templates were tested against their LeetCode examples and brute-force checks on random inputs.

## How to use this with `lc`

1. Fetch a problem with `lc potd`, `lc 2`, or `lc fetch two-sum`. The top of the problem's `README.md` has a **Topics** line listing its LeetCode tags.
2. Match that tag in the table below and open the note.
3. Read **Quick summary** and **Recognize it**, skim the templates, and then solve the problem.
4. If there are no tags or you are unsure which approach fits, check **Which technique?** below.

For example, `#1992 Find All Groups of Farmland` has the tags Array, DFS, BFS, and Matrix, so you can start with [Matrices](02-matrices.md) and check [Graphs](12-graphs.md) for flood fill on connected regions.

## Topics

| # | Note | Covers |
|---|---|---|
| 00 | [Interview Playbook](00-interview-playbook.md) | 7-step interview loop, constraints cheat sheet, dry-run checklist |
| 01 | [Arrays & Hashing](01-arrays-and-hashing.md) | hash maps and sets, prefix sums, Kadane, counting |
| 02 | [Matrices](02-matrices.md) | grids, spiral order, rotate, 2D prefix sums, flood fill |
| 03 | [Two Pointers](03-two-pointers.md) | opposite ends, slow/fast, in-place partition |
| 04 | [Sliding Window](04-sliding-window.md) | subarrays and substrings, counting windows, monotonic deque |
| 05 | [Stack & Queue](05-stack-and-queue.md) | parentheses, expressions, monotonic stack and deque |
| 06 | [Linked List](06-linked-list.md) | reversal, fast/slow pointers, dummy head |
| 07 | [Binary Search](07-binary-search.md) | bisect, rotated arrays, search on the answer |
| 08 | [Trees](08-trees.md) | DFS and BFS traversals, BST, lowest common ancestor |
| 09 | [Heaps](09-heaps.md) | top-K, merging k lists, two heaps, greedy with a heap |
| 10 | [Tries](10-tries.md) | prefix tree, wildcard search, bitwise trie |
| 11 | [Backtracking](11-backtracking.md) | subsets, permutations, combinations, boards |
| 12 | [Graphs](12-graphs.md) | BFS/DFS, topological sort, union-find, Dijkstra, MST |
| 13 | [DP I](13-dp-1d.md) | the DP framework, 1D DP, knapsack, LIS |
| 14 | [DP II](14-dp-2d-and-more.md) | grids, two strings, intervals, trees, bitmasks |
| 15 | [Greedy](15-greedy.md) | intervals, jumps, two passes, greedy with a stack |
| 16 | [Intervals](16-intervals.md) | merge, insert, overlaps, sweep line |
| 17 | [Math & Geometry](17-math-and-geometry.md) | gcd, primes, modular power, digits, coordinates |
| 18 | [Bit Manipulation](18-bit-manipulation.md) | operators, XOR tricks, masks |
| 19 | [Strings](19-strings.md) | string tools, palindromes, Rabin-Karp, KMP |
| 20 | [Sorting](20-sorting.md) | keys and comparators, quickselect, merge sort counting |
| 21 | [Advanced Structures](21-advanced-data-structures.md) | Fenwick tree, segment tree, SortedList, random picks |
| 22 | [Design Problems](22-design-problems.md) | LRU/LFU cache, stack/queue adapters, time-based stores |

## LeetCode topic tags and where they live

| Topic tag on the problem | Note(s) |
|---|---|
| Array, Hash Table, Counting, Prefix Sum | 01 |
| Matrix, Simulation | 02 |
| Two Pointers | 03 |
| Sliding Window | 04 |
| Stack, Queue, Monotonic Stack, Monotonic Queue | 05 |
| Linked List | 06 |
| Binary Search | 07 |
| Tree, Binary Tree, Binary Search Tree, Divide and Conquer | 08 |
| Depth-First Search, Breadth-First Search | 08 for trees, 12 for graphs and grids |
| Heap (Priority Queue) | 09 |
| Trie, Prefix Tree | 10 |
| Backtracking | 11 |
| Graph, Topological Sort, Union Find, Shortest Path, Minimum Spanning Tree | 12 |
| Dynamic Programming, Memoization | 13, 14 |
| Greedy | 15 |
| Sorting | 20 (16 when the input is intervals) |
| Math, Number Theory, Geometry | 17 |
| Bit Manipulation, Bitmask | 18 (14 for bitmask DP) |
| String, String Matching, Rolling Hash | 19 |
| Segment Tree, Binary Indexed Tree, Ordered Set | 21 |
| Design, Data Stream | 22 |

## Which technique?

| When the problem says... | Look at |
|---|---|
| "two numbers that add up to", "duplicates", "seen before", "count each" | 01 hash map |
| "contiguous subarray or substring" | 04, or 01 when values can be negative (prefix sums) |
| sorted input, "first/last occurrence", "smallest value such that" | 07 |
| "next greater/smaller", brackets, nested structure | 05 |
| "k largest/closest/most frequent", "merge k lists", "median of a stream" | 09 |
| "return all subsets/permutations/combinations/paths" | 11 |
| "prerequisites", "order", "cycle in dependencies" | 12 topological sort |
| islands, "connected", "minimum steps/moves" | 12 BFS, DFS, or union-find |
| "number of ways", "minimum cost", "longest subsequence" | 13, 14 DP |
| "minimum number of intervals/arrows/jumps" and the input can be sorted | 15, 16 |
| a linked list, "in place", "cycle", "middle" | 06 |
| the root of a tree, "depth", "ancestor", "BST" | 08 |
| many words that share prefixes, autocomplete | 10 |
| values fit in an integer, "appears once/twice", subsets as masks | 18 |
| range updates plus range queries | 01 (difference array), 21 (Fenwick or segment tree) |
| "design a class" with some operations | 22 |
| constraints are small (n <= 20) and it asks for all ways | 11, or 14 (bitmask DP) |

## Suggested order

- [ ] 01 Arrays & Hashing
- [ ] 02 Matrices
- [ ] 03 Two Pointers
- [ ] 04 Sliding Window
- [ ] 05 Stack & Queue
- [ ] 06 Linked List
- [ ] 07 Binary Search
- [ ] 08 Trees
- [ ] 09 Heaps
- [ ] 10 Tries
- [ ] 11 Backtracking
- [ ] 12 Graphs
- [ ] 13 DP I
- [ ] 14 DP II
- [ ] 15 Greedy
- [ ] 16 Intervals
- [ ] 19 Strings
- [ ] 20 Sorting
- [ ] 17 Math & Geometry
- [ ] 18 Bit Manipulation
- [ ] 22 Design Problems
- [ ] 21 Advanced Structures

## Solved problems and their topics

| Problem | Topic | Note |
|---|---|---|
| [2. Add Two Numbers](../problems/2-add-two-numbers/solution.py) | linked list, digit carry | 06, 17 |
| [1992. Find All Groups of Farmland](../problems/1992-find-all-groups-of-farmland/solution.py) | matrix scan, connected regions | 02, 12 |
| [2088. Count Fertile Pyramids in a Land](../problems/2088-count-fertile-pyramids-in-a-land/solution.py) | DP on a grid | 14 |

## Adding a note

- Name it `NN-topic.md` and keep the sections (Quick summary, Recognize it, Core concepts, Templates, Problem list, Pitfalls, Related notes).
- Add a row to both tables above.
- Link the related notes at the bottom of the file.
