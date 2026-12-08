# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Richat1801/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-entry/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Richat1801/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-entry/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only), built for
the [make.fun competition](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

`main.py` reads the batch of cases from `/input/<id>.in` and writes one maximum
total value per case to `/output/<id>.out`. For each case it picks, by the bound
the case meets, the fastest exact method:

- **all items fit** — the answer is the total value;
- **DP over capacities** when `n * W <= 2,000,000`;
- **DP over values** when `n * total-value <= 2,000,000`;
- **meet in the middle** when `n <= 32`;
- a Pareto-frontier pass as a last-resort fallback.

The capacity/value DPs run their inner merge as tight list comprehensions over
the previous item's table (slice-assigned back in place), so the hot loop stays
in C-level list operations.

Validated against the kit's four public examples (all pass) and against an
independent textbook implementation on 1,000 randomized cases across all four
bound kinds, plus synthetic hidden-style batches (1,500 small cases, 20,000-item
cases, meet-in-the-middle cases, value-DP cases) — all inside their time caps.
