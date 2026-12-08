"""Exact 0/1 knapsack solver for a batch of cases.

Reads the single batch file found under /input and writes one answer
line per case to the matching file under /output.  Standard input is
closed and standard output is ignored by the grader, so everything
goes through files.

Per case the cheapest exact method is picked from the bounds the case
is guaranteed to meet: DP over capacities, DP over values, meet in the
middle, or the trivial all-fit sum.  A dominance-pruned frontier is
kept as a fallback for anything outside those bounds.
"""

import os
from bisect import bisect_right

CAP_LIMIT = 2_000_000
VAL_LIMIT = 2_000_000


def solve_capacity(items, cap):
    """DP over capacities; best value for every capacity up to cap."""
    best = [0] * (cap + 1)
    for w, v in items:
        # new[c] = max(old[c], old[c - w] + v) for c >= w; the
        # comprehension runs the inner loop at C speed.
        upper = best[w:]
        lower = best
        best[w:] = [a if a >= b + v else b + v
                    for a, b in zip(upper, lower)]
    return best[cap]


def solve_values(items, cap, total_value):
    """DP over values; lightest weight reaching each value."""
    inf = cap + 1
    lightest = [inf] * (total_value + 1)
    lightest[0] = 0
    for w, v in items:
        upper = lightest[v:]
        lower = lightest
        lightest[v:] = [a if a <= b + w else b + w
                        for a, b in zip(upper, lower)]
    # Largest value whose lightest weight still fits.
    ans = 0
    for value, weight in enumerate(lightest):
        if weight <= cap:
            ans = value
    return ans


def solve_case(n_items, cap, raw):
    """Exact optimum for one case; raw holds (weight, value) pairs."""
    usable = [(w, v) for w, v in raw if w <= cap and v > 0]
    if not usable:
        return 0
    total_weight = 0
    total_value = 0
    for w, v in usable:
        total_weight += w
        total_value += v
    if total_weight <= cap:
        return total_value
    n = len(usable)
    if n * cap <= CAP_LIMIT:
        return solve_capacity(usable, cap)
    if n * total_value <= VAL_LIMIT:
        return solve_values(usable, cap, total_value)
    if n <= 30:
        return solve_mitm(usable, cap)
    return solve_frontier(usable, cap)


def _subset_sums(items, cap):
    """All (weight, value) subset sums of items, pruned to non-dominated."""
    sums = [(0, 0)]
    for w, v in items:
        extra = [(sw + w, sv + v) for sw, sv in sums if sw + w <= cap]
        sums.extend(extra)
    sums.sort()
    pruned = []
    best_value = -1
    for sw, sv in sums:
        if sv > best_value:
            pruned.append((sw, sv))
            best_value = sv
    return pruned


def solve_mitm(items, cap):
    """Meet in the middle for at most 30 usable items."""
    half = len(items) // 2
    left = _subset_sums(items[:half], cap)
    right = _subset_sums(items[half:], cap)
    right_weights = [w for w, _ in right]
    right_values = [v for _, v in right]
    ans = 0
    for w, v in left:
        room = cap - w
        idx = bisect_right(right_weights, room) - 1
        if idx >= 0:
            total = v + right_values[idx]
            if total > ans:
                ans = total
    return ans


def solve_frontier(items, cap):
    """Sparse dominance-pruned DP; exact fallback for odd cases."""
    frontier = [(0, 0)]
    for w, v in items:
        merged = []
        extra = [(fw + w, fv + v) for fw, fv in frontier
                 if fw + w <= cap]
        i = j = 0
        extra.sort()
        # Merge the old frontier with the shifted one, keeping the
        # best value seen for each weight, then drop dominated pairs.
        combined = []
        a = frontier
        b = extra
        while i < len(a) or j < len(b):
            if j >= len(b) or (i < len(a) and a[i][0] <= b[j][0]):
                combined.append(a[i])
                i += 1
            else:
                combined.append(b[j])
                j += 1
        best_value = -1
        for fw, fv in combined:
            if fv > best_value:
                merged.append((fw, fv))
                best_value = fv
        frontier = merged
    return frontier[-1][1] if frontier else 0


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    names.sort()
    in_path = os.path.join(in_dir, names[0])
    stem = names[0][:-3]
    out_path = os.path.join(out_dir, stem + ".out")
    with open(in_path, "rb") as handle:
        tokens = handle.read().split()
    numbers = list(map(int, tokens))
    pos = 0
    cases = numbers[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        n = numbers[pos]
        cap = numbers[pos + 1]
        pos += 2
        raw = []
        for _ in range(n):
            raw.append((numbers[pos], numbers[pos + 1]))
            pos += 2
        answers.append(str(solve_case(n, cap, raw)))
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w") as handle:
        handle.write("\n".join(answers))
        handle.write("\n")


if __name__ == "__main__":
    main()
