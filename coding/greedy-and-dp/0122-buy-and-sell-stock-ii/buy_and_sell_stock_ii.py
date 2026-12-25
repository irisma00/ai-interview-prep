"""Best Time to Buy and Sell Stock II:
https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/
"""
from functools import lru_cache


def max_profit_brute(prices):
    """Each day: skip, or buy or sell. O(2^n) time, O(n) space."""
    def best_from(day, holding):
        if day == len(prices):
            return 0
        skip = best_from(day + 1, holding)
        if holding:
            return max(skip, prices[day] + best_from(day + 1, False))
        return max(skip, -prices[day] + best_from(day + 1, True))

    return best_from(0, False)


def max_profit_memo(prices):
    """The same recursion with only 2n different states.
    O(n) time, O(n) space."""
    @lru_cache(maxsize=None)
    def best_from(day, holding):
        if day == len(prices):
            return 0
        skip = best_from(day + 1, holding)
        if holding:
            return max(skip, prices[day] + best_from(day + 1, False))
        return max(skip, -prices[day] + best_from(day + 1, True))

    return best_from(0, False)


def max_profit_states(prices):
    """Keep the best profit with and without a share. O(n) time, O(1) space."""
    cash, hold = 0, float("-inf")
    for price in prices:
        cash, hold = max(cash, hold + price), max(hold, cash - price)
    return cash


def max_profit(prices):
    """Greedy: add up every rise from one day to the next.
    O(n) time, O(n) space for the slice."""
    return sum(max(0, today - yesterday)
               for yesterday, today in zip(prices, prices[1:]))
