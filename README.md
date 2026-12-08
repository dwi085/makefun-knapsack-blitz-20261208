# 0/1 Knapsack Blitz — Fastest Solver

[![0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/dwi085/makefun-knapsack-blitz-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/dwi085/makefun-knapsack-blitz-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact, fast 0/1 knapsack solver in pure Python 3.13 (stdlib only) for the
[make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## How it works

`main.py` reads the batch of cases from `/input/<id>.in` and writes one
optimal total value per case to `/output/<id>.out` (file I/O, not stdin/stdout).

Each case is solved exactly by picking the cheapest method among the four
bounds the task guarantees:

1. **DP over capacities** when `n * W` is small (list-comprehension inner
   loop, C-speed element work).
2. **DP over values** (min weight per value) when `n * total value` is small.
3. **Meet in the middle** when `n <= 30` (subset enumeration + sorted
   Pareto frontier + binary search).
4. **All fit** when total usable weight is `<= W` — the answer is the total
   value.

Useless items (weight `> W`, value `0`) are dropped first. The program is
deterministic: two runs produce byte-identical output.

## Verification

All 4 public examples match `examples/reference/*.out` exactly, two runs
byte-identical. Stress-tested against independent reference implementations
(plain DP / brute force): N=20000 W=60, N=500 small values, n=30
meet-in-the-middle (small and huge values), all-fit with W=10^18, and edge
cases (N=0, W=0, all items too heavy, zero values, duplicates).

## License

MIT — see [LICENSE](LICENSE). SPDX-License-Identifier: MIT.
