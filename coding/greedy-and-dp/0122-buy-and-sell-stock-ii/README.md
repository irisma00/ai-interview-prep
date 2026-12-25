# 122. Best Time to Buy and Sell Stock II
<!-- id: lc-122 | difficulty: Medium | related: lc-121, lc-53 -->

## Problem

You get the price of a stock for each day. You may buy and sell as often as you like, but you can hold at most one share at a time. Return the largest total profit. There are up to 30,000 days. [Full problem on LeetCode](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/).

Example: for `[4,1,6,5,9,2]` the answer is 9. Buy at 1 and sell at 6, then buy at 5 and sell at 9.

Code: [buy_and_sell_stock_ii.py](buy_and_sell_stock_ii.py)

## Ask first

| Question | Why it matters |
|---|---|
| Is the number of trades unlimited? | Yes. With a limit, the simple solution fails. |
| Is there a fee, or a waiting day after a sale? | No. Either one also needs a different solution. |
| Can I sell and buy on the same day? | Yes. At the same price this equals keeping the share. |
| Can I sell a share that I do not own? | No. |
| Only the profit, or also the trades? | Only the profit. |
| How many days? | 30,000. O(n^2) is about 900 million steps, and one recursive call per day passes Python's limit of 1000. |

## Key idea

The profit of one trade is the sum of the daily changes it covers, because the prices in between cancel: 9 - 1 = (6 - 1) + (5 - 6) + (9 - 5). So the best plan takes every day on which the price rises and skips every day on which it falls.

## Approaches

| Approach | Function | Time | Extra space |
|---|---|---|---|
| Try every choice | `max_profit_brute` | O(2^n) | O(n) |
| The same with a cache | `max_profit_memo` | O(n) | O(n) |
| Two states | `max_profit_states` | O(n) | O(1) |
| Add up the rises | `max_profit` | O(n) | O(n) as written, O(1) with an index |

`max_profit` is written with `zip(prices, prices[1:])`. The slice copies the list, which takes O(n) space. A loop over `i` that compares `prices[i]` with `prices[i - 1]` needs O(1).

`max_profit_memo` goes one call deeper per day, so it fails with `RecursionError` at about 1,000 days under Python's default limit.

**The two states.** At the end of each day there are two situations.

- `cash`: the best balance so far if you own no share.
- `hold`: the best balance so far if you own one share.

| Move | New value |
|---|---|
| Sell at `price` | `cash = hold + price` |
| Buy at `price` | `hold = cash - price` |
| Do nothing | both stay |

`hold` is often negative. That is not a loss. The share is paid for and not sold yet. The answer is `cash`, because a share that is never sold only costs money.

**Proof that adding up the rises is optimal.** Let G be the sum of all positive daily changes.

1. *No plan earns more than G.* Each trade earns the sum of the daily changes it covers. At most one share is held, so trades do not overlap, and each change counts at most once. Leaving out the negative changes and adding the missing positive ones can only increase the sum. So every plan earns at most G.
2. *The rule earns G.* Buy the day before each rise and sell on the day of the rise. These trades do not overlap.

The number of trades plays no role in the proof. It would matter if trades were limited.

## Pitfalls

- Using the rule for problems with a fee, a waiting day or a trade limit. It is wrong there.
- Selling with `cash + price`. A sale has to start from `hold`.
- Starting `hold` at 0. That is a free share. It must start at minus infinity.
- Updating the two states one after the other. Here it gives the same result, but it breaks variants such as the waiting day. Assign both at once.

## Mock interview

**Interviewer:** You get a list of daily prices for one stock. You can buy and sell as often as you like. What is the largest profit?

**Candidate:** I can hold at most one share, so I have to sell before I buy again?

**Interviewer:** Yes.

**Candidate:** Let me take `[4,1,6,5,9,2]`. Buying at 1 and selling at 6 gives 5. Buying at 5 and selling at 9 gives 4. The total is 9. A single trade from 1 to 9 gives only 8. Is that the idea?

**Interviewer:** Exactly.

**Candidate:** Is there a limit on the number of trades, a fee, or a waiting time after a sale?

**Interviewer:** None of these.

**Candidate:** Can I sell and buy on the same day? And can I sell a share that I do not own?

**Interviewer:** The first is allowed, the second is not.

**Candidate:** Do I return only the profit, and 0 if no profit is possible?

**Interviewer:** Yes.

**Candidate:** How many days are there?

**Interviewer:** Up to 30,000. Prices are integers from 0 to 10,000.

**Candidate:** Then O(n^2) would be about 900 million steps, too slow in Python. I aim for O(n). I also want a loop at the end, because one recursive call per day would pass Python's default limit of 1000.

**Interviewer:** How do you start?

**Candidate:** With a simple solution that is clearly correct. On each day I either hold a share or I do not. If I hold one, I can sell or wait. If I do not, I can buy or wait. I try both and take the better result.

```python
def max_profit_brute(prices):
    def best_from(day, holding):
        if day == len(prices):
            return 0
        skip = best_from(day + 1, holding)
        if holding:
            return max(skip, prices[day] + best_from(day + 1, False))
        return max(skip, -prices[day] + best_from(day + 1, True))

    return best_from(0, False)
```

There are two choices per day, so O(2^n).

**Interviewer:** How do you speed it up?

**Candidate:** `best_from` depends only on the day and on whether I hold a share. That is 2n different calls, so a cache brings it down to O(n). But the recursion is still n calls deep. So I turn it into a loop with two numbers. `cash` is the best balance if I own nothing at the end of the day. `hold` is the best balance if I own a share.

```python
def max_profit_states(prices):
    cash, hold = 0, float("-inf")
    for price in prices:
        cash, hold = max(cash, hold + price), max(hold, cash - price)
    return cash
```

**Interviewer:** What does a negative `hold` mean?

**Candidate:** I have paid for a share and not sold it yet. After buying at 4, `hold` is -4. When I sell at price p, I get `hold + p`.

**Interviewer:** Why does `hold` start at minus infinity?

**Candidate:** Before the first day I cannot own a share. With 0 I could sell a share that I never bought.

**Interviewer:** Good. That is O(n) time and O(1) space. Is there something even simpler?

**Candidate:** I think so. If I buy on one day and sell on a later day, my profit is the sum of the daily changes in between, because the middle prices cancel. So I would like to collect all positive changes and none of the negative ones. In my example the changes are -5, +5, -1, +4, -7. The positive ones add up to 9.

**Interviewer:** For `[1,2,3]` that means two trades, 1 to 2 and 2 to 3. Is that a problem?

**Candidate:** No. Selling and buying at 2 on the same day is the same as holding the share. It is one trade from 1 to 3 with the same profit.

**Interviewer:** Can you prove that no plan does better?

**Candidate:** Each trade earns the sum of the daily changes it covers. I hold at most one share, so trades do not overlap, and each change is counted at most once. If I drop the negative changes and add the positive ones that were missed, the sum can only grow. So no plan earns more than the sum of all positive changes. And I can reach that sum: buy the day before each rise and sell on the day of the rise.

**Interviewer:** Does the proof depend on the number of trades?

**Candidate:** No. But if trades were limited, the second part could fail. For `[2,4,3,12]` the rule gives 11 with two trades. With one trade the best is 10.

**Interviewer:** Write the final code.

**Candidate:**

```python
def max_profit(prices):
    return sum(max(0, today - yesterday)
               for yesterday, today in zip(prices, prices[1:]))
```

**Interviewer:** Run it on your example.

**Candidate:** The pairs from `[4,1,6,5,9,2]` are:

| yesterday | today | added | total |
|---|---|---|---|
| 4 | 1 | 0 | 0 |
| 1 | 6 | 5 | 5 |
| 6 | 5 | 0 | 5 |
| 5 | 9 | 4 | 9 |
| 9 | 2 | 0 | 9 |

It returns 9.

**Interviewer:** Complexity?

**Candidate:** O(n) time. Every price must be read, so that is optimal. The slice `prices[1:]` copies the list, so this version uses O(n) space. With an index loop it is O(1).

**Interviewer:** Which cases would you test?

**Candidate:** One day gives 0, because there are no pairs. Falling prices give 0. Equal prices give 0. Rising prices give the last price minus the first. A zigzag has many small trades. And I would compare the short version with the brute force on random short lists.

**Interviewer:** Now I want the trades too.

**Candidate:** I walk down to a low point, note the day, walk up to the next high point, and store the pair. For my example that gives days (1, 2) and (3, 4), counted from 0. It is still O(n).

```python
def get_trades(prices):
    trades, day, last = [], 0, len(prices) - 1
    while day < last:
        while day < last and prices[day + 1] <= prices[day]:
            day += 1
        buy = day
        while day < last and prices[day + 1] >= prices[day]:
            day += 1
        if day > buy:
            trades.append((buy, day))
    return trades
```

**Interviewer:** What if each sale costs a fee?

**Candidate:** Then the short rule fails. Take `[1,3,2,8]` with a fee of 2. If I take only rises larger than the fee, I skip 1 to 3 and earn 6 - 2 = 4 from 2 to 8. Buying at 1 and waiting until 8 earns 7 - 2 = 5. The rule has to decide about the first rise too early. The version with two states does not. `hold` remembers that I could still own the share from day 0. I only change the sale to `hold + price - fee`. This is [LeetCode 714](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-transaction-fee/).

```python
def max_profit_fee(prices, fee):
    cash, hold = 0, float("-inf")
    for price in prices:
        cash, hold = max(cash, hold + price - fee), max(hold, cash - price)
    return cash
```

**Interviewer:** And if I have to wait one day after each sale?

**Candidate:** Then "no share" is two situations: I sold today and cannot buy tomorrow, or I am free to buy. I use three states: `hold`, `sold` and `rest`. I can buy only from `rest`, and `sold` turns into `rest` one day later. All three are updated at once. If I updated `sold` first and used the new value for `rest`, the waiting day would disappear. This is [LeetCode 309](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/).

```python
def max_profit_cooldown(prices):
    hold, sold, rest = float("-inf"), float("-inf"), 0
    for price in prices:
        hold, sold, rest = (max(hold, rest - price), hold + price,
                            max(rest, sold))
    return max(sold, rest)
```

**Interviewer:** At most k trades?

**Candidate:** I keep `hold` and `cash` for each number of trades from 1 to k. Buying for trade j starts from the best balance after j - 1 trades. That is O(n k) time and O(k) space. The short rule needs at most n / 2 trades, so if k is at least n / 2, the limit has no effect and I can use it. This is [LeetCode 188](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iv/).

**Interviewer:** Last one. The prices arrive live.

**Candidate:** The short rule already works that way. I keep the previous price and the profit so far. Each new price takes constant time, and the profit is always the best one up to that moment.
