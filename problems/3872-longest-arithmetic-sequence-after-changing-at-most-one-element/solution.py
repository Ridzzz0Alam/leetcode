class Solution:
    """
    Approach
        Prefix/suffix arithmetic streak DP with two directional passes.
        1. get_streak(nums) computes streak[k + 1] = length of the longest arithmetic
           subarray ending at index k (with 0 padding at index 0).
        2. Running get_streak on nums[::-1] and reversing gives streak1[k] = length of
           the longest arithmetic subarray starting at index k (with 0 padding at index n).
        3. Consider three ways to use at most one replacement inside get_longest(nums):
           - Extend the longest existing arithmetic run by 1 at either end (if best != n).
           - Bridge two runs of length >= 2 across a replaced nums[i + 1] when both runs
             have the same step c and nums[i] + 2 * c == nums[i + 2].
           - Extend a left run of length >= 2 across a replaced nums[i + 1] into a single
             right anchor nums[i + 2] (length streak[i + 1] + 2).
        4. Call get_longest on both nums and nums[::-1] so the symmetric case (a single
           left anchor bridging into a right run of length >= 2) is also covered.

    Edge cases
        - Constraints guarantee n >= 4, so initializing streak = [0, 1, 2] is always valid.
        - Array is already arithmetic (best == n). Guarded by `if best != n` so we never
          return n + 1.
        - Only one element attaches on the left (e.g. [9, 99, 5, 3, 1]). Caught by the
          second call get_longest(nums[::-1]).
        - Odd gap between nums[i] and nums[i + 2]. Integer step c cannot satisfy
          nums[i] + 2 * c == nums[i + 2], so bridging safely skips it.
        - Replacement value can be negative or outside [1, 10^5] (Example 2 uses -2).

    Complexity
        Time  O(n) for two get_longest passes, each doing linear scans.
        Space O(n) for streak arrays and reversed slices.
    """

    def longestArithmetic(self, nums: List[int]) -> int:
        n = len(nums)

        def get_longest(nums):

            def get_streak(nums):
                # Pad index 0 with 0 so streak[k + 1] holds the arithmetic run ending at k.
                # Any 1 element has length 1, and any 2 elements form an arithmetic run of 2.
                streak = [0, 1, 2]

                for i in range(2, n):
                    current = streak[-1]
                    if nums[i] - nums[i - 1] == nums[i - 1] - nums[i - 2]:
                        current += 1
                    else:
                        current = 2
                    streak.append(current)
                return streak

            # streak[i + 1] = longest arithmetic run ending at index i.
            streak = get_streak(nums)
            # Reversing nums and reversing back puts the 0 padding at index n,
            # so streak1[k] = longest arithmetic run starting at index k.
            streak1 = get_streak(nums[::-1])[::-1]

            # Option 1 is extending the longest untouched run by replacing an edge neighbor.
            best = max(streak)
            if best != n:
                best = best + 1

            # Option 2 is replacing nums[i + 1] to join a left run (ending at i, len >= 2)
            # and a right run (starting at i + 2, len >= 2) that share the same step c.
            for i in range(1, n - 3):
                if nums[i] - nums[i - 1] == nums[i + 3] - nums[i + 2]:
                    c = nums[i] - nums[i - 1]
                    if nums[i] + c * 2 == nums[i + 2]:
                        best = max(best, streak[i + 1] + 1 + streak1[i + 2])

            # Option 3 is replacing nums[i + 1] to extend a left run (ending at i) by 2
            # elements (nums[i + 1] and nums[i + 2]) when nums[i + 2] matches step c.
            for i in range(1, n - 2):
                c = nums[i] - nums[i - 1]
                if nums[i] + c * 2 == nums[i + 2]:
                    best = max(best, streak[i + 1] + 2)
            return best

        # Running forward and reversed covers bridging from either direction symmetrically.
        return max(get_longest(nums), get_longest(nums[::-1]))
