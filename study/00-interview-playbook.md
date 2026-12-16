# 00. Interview Playbook

> A repeatable step-by-step routine for solving an unfamiliar problem calmly under interview pressure.

## Quick summary

Follow this 7-step loop from first reading the prompt to wrapping up.

1. Read carefully and clarify constraints.
2. Spot the topic and state a brute-force baseline.
3. Ask what work is repeated and optimize.
4. Check edge cases before coding.
5. Write clean code while explaining your choices.
6. Dry-run your actual code line by line.
7. State the final time and space complexity.

## 1. Read carefully and clarify constraints

- Restate the goal in your own words to confirm you and the interviewer agree on what is asked.
- Ask about edge inputs right away, such as empty inputs, negative numbers, duplicates, single elements, sorted vs unsorted order, and whether mutating the input is allowed.
- Use the input size `n` in the constraints to narrow down the target complexity.

| Input constraint | Target complexity | Common approaches |
|---|---|---|
| `n <= 20` | `O(2^n)` or `O(n!)` | backtracking, bitmask DP |
| `n <= 10^3` | `O(n^2)` | 2D DP, nested loops |
| `n <= 10^5` | `O(n log n)` or `O(n)` | sorting, two pointers, sliding window, heap, 1D DP, hash map |
| `n >= 10^8` | `O(log n)` or `O(1)` | binary search, math |

## 2. Spot the topic and state a brute force

- Scan the prompt for phrasing clues using the lookup table in [study/README.md](README.md).
- Name the brute-force approach out loud along with its time complexity ("checking every pair is `O(n^2)`").
- Do not write the brute-force code unless the interviewer asks for it. Use it as your baseline for correctness and optimization.

## 3. Optimize by finding repeated work

Ask what makes the brute force slow and pick the matching fix.

| Why brute force is slow | Way to optimize |
|---|---|
| Re-scanning for pairs or counts | Trade space for time with a hash map or set |
| Re-computing identical subproblems | Top-down memoization (`@cache`) or bottom-up DP |
| Re-scanning an entire subarray | Sliding window or monotonic stack/deque |
| Input is sorted or feasibility is monotone | Binary search or two pointers |
| Repeatedly picking the min or max | Heap (priority queue) |

Before typing code, trace one small example with your optimized idea and agree on the time and space complexity with the interviewer.

## 4. Check edge cases before coding

Run through a quick checklist before writing the first line.

- Minimum sizes (`n == 0`, `n == 1`, `n == 2`)
- All equal values, strictly increasing, or strictly decreasing
- Negative numbers, zeros, and 32-bit overflow bounds
- Duplicate values and tie-breaking rules
- Disconnected components or unreachable targets in graphs

## 5. Write clean code while narrating

- Pick clear variable names so index math stays readable (`left_streak` instead of `a1`).
- Extract small helpers when a piece of logic repeats or gets deeply nested.
- Keep control flow flat with early returns.
- Talk through why you are writing a branch or invariant, not just reading syntax aloud.

## 6. Dry-run line by line

- Trace the **actual** code you wrote (not what you meant to write) on one normal example and one edge case (`n == 1` or duplicates).
- Update variables by hand after each line.
- Double-check loop bounds (`< n` vs `<= n`), off-by-one indexes, and base cases.

## 7. State final complexity

- Give both **time complexity** and **extra space complexity** clearly, and mention what each term comes from (input size, recursion stack, DP table, or output).

## Practicing locally with `lc`

Running the same habit on daily practice makes it automatic in interviews.

1. Fetch a problem with `lc potd` or `lc <number>`.
2. Open the matching topic note from `study/` only after spending 5 to 10 minutes trying to spot the pattern yourself.
3. Write a brute force in `brute.py` (`lc test --init-brute`) and check your optimized code with `lc test --all`.
4. Review edge cases and log your key takeaway with `lc done`.
