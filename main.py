#!/usr/bin/env python3
"""0/1 Knapsack Blitz solver.

Reads a batch of cases from /input/<id>.in, writes one optimal total value
per case to /output/<id>.out. Exact, deterministic, stdlib only.

Per case the method is picked from the four bounds the task guarantees:
  (1) n * W small        -> DP over capacities
  (2) n * total value small -> DP over values (min weight per value)
  (3) n <= 30            -> meet in the middle
  (4) everything fits   -> sum of all values
The cheapest available method is used. DP inner loops are list
comprehensions (C-speed element work) instead of explicit Python loops.
"""

import os
from bisect import bisect_right

LIMIT = 2_000_000


def dp_weight(items, W):
    """0/1 knapsack by capacity. dp[c] = best value with capacity c."""
    dp = [0] * (W + 1)
    for w, v in items:
        seg = dp[:W + 1 - w]
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], seg)]
    return dp[W]


def dp_value(items, total_v, W):
    """0/1 knapsack by value. dp[x] = min weight reaching value x."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        seg = dp[:total_v + 1 - v]
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], seg)]
    best = total_v
    while dp[best] > W:
        best -= 1
    return best


def _subsets(part, W):
    subs = [(0, 0)]
    for w, v in part:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    return subs


def mitm(items, W):
    """Meet in the middle for n <= 30."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for wa, va in left:
        i = bisect_right(rw, W - wa) - 1
        if i >= 0:
            tot = va + rv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_case(items, W):
    """items: usable (weight <= W, value > 0) (weight, value) pairs."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cost_w = n * W
    cost_v = n * total_v
    method = None
    cost = None
    if cost_w <= LIMIT:
        method, cost = 'w', cost_w
    if cost_v <= LIMIT and (cost is None or cost_v < cost):
        method, cost = 'v', cost_v
    if n <= 30:
        cost_m = (1 << (n // 2 + 1)) * 4
        if cost is None or cost_m < cost:
            method, cost = 'm', cost_m
    if method is None:
        # Unreachable per the task guarantees; fall back to cheaper DP.
        method = 'w' if cost_w <= cost_v else 'v'
    if method == 'w':
        return dp_weight(items, W)
    if method == 'v':
        return dp_value(items, total_v, W)
    return mitm(items, W)


def main():
    in_dir = '/input'
    names = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    case_id = names[0][:-3]
    with open(os.path.join(in_dir, names[0]), 'rb') as fh:
        nums = list(map(int, fh.read().split()))
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n_in = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n_in):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if v > 0 and w <= W:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    os.makedirs('/output', exist_ok=True)
    with open(os.path.join('/output', case_id + '.out'), 'w') as fh:
        fh.write('\n'.join(out) + '\n' if out else '')


if __name__ == '__main__':
    main()
