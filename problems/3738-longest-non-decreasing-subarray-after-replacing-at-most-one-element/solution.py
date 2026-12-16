from operator import ge, le


class Solution:
    """
    Approach
        Two-pass prefix/suffix streak DP.
        1. Compute how long a non-decreasing run extends ending at each index (left to right).
        2. Compute how long a non-decreasing run extends starting at each index (right to left).
        3. Either extend the longest existing run by 1 (replacing a neighbor at its edge), or
           replace a middle element nums[i + 1] to merge the run ending at i with the run
           starting at i + 2 whenever nums[i] <= nums[i + 2].

    Edge cases
        - Array is already non-decreasing (best == n). We guard with `if best != n` so we
          never return n + 1.
        - n == 1. Returns 1 because `best == n == 1` and the bridge loop does not run.
        - n == 2 (e.g. [5, 1]). `best` starts at 1, `best != 2` bumps it to 2, and the bridge
          loop is skipped.
        - Replacing an element right before or after a streak (e.g. [5, 1, 2, 3]). Handled by
          the `best + 1` step without needing the bridge loop.
        - Equal adjacent elements. Using `ge` (>=) forward and `le` (<=) in reverse keeps
          duplicates in the same non-decreasing streak.

    Complexity
        Time  O(n) for two linear passes, list reversals, and one bridge scan.
        Space O(n) for the prefix streak list, suffix streak list, and reversed copy.
    """

    def longestSubarray(self, nums: List[int]) -> int:
        n = len(nums)

        def get_streak(nums, op):
            # Pad index 0 with 0 so streak[k + 1] holds the run length ending at nums[k].
            streak = [0, 1]
            for i in range(1, n):
                curr = streak[-1]
                if op (nums[i], nums[i - 1]):
                    curr += 1
                else:
                    curr = 1
                streak.append(curr)
            return streak

        # streak[i + 1] = longest non-decreasing subarray ending at index i.
        streak = get_streak(nums, ge)
        # Reversing nums and using `<=` finds run lengths from right to left.
        # Reversing the returned list puts the 0 padding at the end (index n),
        # so streak1[k] holds the longest non-decreasing subarray starting at index k.
        streak1 = get_streak(nums[::-1], le)[::-1]

        # Option 1 is extending the best untouched streak by replacing one neighbor next to it.
        best = max(streak)
        if best != n:
            best = best + 1

        # Option 2 is replacing nums[i + 1] with any value in [nums[i], nums[i + 2]]
        # to join the left streak ending at i and the right streak starting at i + 2.
        for i in range(n - 2):
            if nums[i] <= nums[i + 2]:
                best = max(best, streak[i + 1] + 1 + streak1[i + 2])

        return best
