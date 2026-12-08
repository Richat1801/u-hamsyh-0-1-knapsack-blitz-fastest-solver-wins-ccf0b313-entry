"""Exact 0/1 knapsack solver.

Reads the batch of cases from /input/<id>.in (the only file in /input) and
writes one answer per case to /output/<id>.out.

Per case, with n the number of usable items (weight <= W, value > 0):
  * if every usable item fits, the answer is their total value;
  * else pick the cheapest exact method the case's bound allows:
      - DP over capacities when n * W <= 2,000,000,
      - DP over values when n * total-value <= 2,000,000,
      - meet in the middle when n <= 32,
      - a Pareto-frontier pass as a last-resort fallback.
Standard library only, no network, deterministic.
"""

import os
from bisect import bisect_right

LIMIT = 2_000_000


def cap_dp(W, items):
    """Max value with capacity W; DP over capacities, one pass per item.

    dp[c] is the best value achievable with capacity exactly c (or less,
    since dp is non-decreasing).  Both halves of the merge read only the
    previous item's list, which is exactly the 0/1 (take-each-item-at-most-
    once) semantics; the slice assignment writes the merged tail back in
    place so no full copy of the table is made per item.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        tail = dp[w:]
        shifted = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = [a if a >= b else b for a, b in zip(tail, shifted)]
    return dp[W]


def val_dp(W, items, total_value):
    """Max value with capacity W; DP over values.

    dp[t] is the least weight achieving total value exactly t (INF when
    unreachable).  The answer is the largest t with dp[t] <= W.
    """
    INF = 1 << 62
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        tail = dp[v:]
        shifted = [x + w for x in dp[:total_value + 1 - v]]
        dp[v:] = [a if a <= b else b for a, b in zip(tail, shifted)]
    for t in range(total_value, -1, -1):
        if dp[t] <= W:
            return t
    return 0


def _subsets(part, W):
    """All (weight, value) subset sums of part with weight <= W, pruned to
    the Pareto frontier: sorted by weight, values strictly increasing."""
    subs = [(0, 0)]
    for w, v in part:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    subs.sort()
    pruned = []
    best = -1
    for w, v in subs:
        if v > best:
            pruned.append((w, v))
            best = v
    return pruned


def mitm(W, items):
    """Meet in the middle: split the items, enumerate both halves' subset
    sums (pruned to their Pareto frontiers), then pair them with a binary
    search.  Exact for any n, fast while n is small."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    r_weights = [w for w, _ in right]
    r_values = [v for _, v in right]
    ans = 0
    for w, v in left:
        i = bisect_right(r_weights, W - w) - 1
        if i >= 0:
            tot = v + r_values[i]
            if tot > ans:
                ans = tot
    return ans


def frontier_dp(W, items):
    """Exact Pareto-frontier pass: keep, item by item, every (weight, value)
    pair no other pair beats.  Slower than the DPs, but exact on any input;
    used only if no bound above applies (the rules say that never happens)."""
    pairs = [(0, 0)]
    for w, v in items:
        new = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
        merged = sorted(pairs + new)
        pruned = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                pruned.append((pw, pv))
                best = pv
        pairs = pruned
    return pairs[-1][1]


def solve_one(W, items):
    """Maximum total value of a subset of items with total weight <= W."""
    if W <= 0:
        return 0
    usable = []
    total_weight = 0
    total_value = 0
    for w, v in items:
        if w <= W and v > 0:
            usable.append((w, v))
            total_weight += w
            total_value += v
    if not usable:
        return 0
    if total_weight <= W:
        return total_value

    n = len(usable)
    cap_cost = n * (W + 1) if n * W <= LIMIT else None
    val_cost = n * (total_value + 1) if n * total_value <= LIMIT else None
    mitm_cost = None
    if n <= 32:
        mitm_cost = ((1 << (n // 2)) + (1 << (n - n // 2))) * 24

    method = None
    best_cost = None
    for cost, name in ((cap_cost, "cap"), (val_cost, "val"),
                       (mitm_cost, "mitm")):
        if cost is not None and (best_cost is None or cost < best_cost):
            best_cost = cost
            method = name

    if method == "cap":
        return cap_dp(W, usable)
    if method == "val":
        return val_dp(W, usable, total_value)
    if method == "mitm":
        return mitm(W, usable)
    return frontier_dp(W, usable)


def main():
    in_dir = "/input"
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))

    pos = 0
    T = nums[pos]
    pos += 1
    answers = []
    for _ in range(T):
        N = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(N):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_one(W, items)))

    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join("/output", out_name), "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


if __name__ == "__main__":
    main()
