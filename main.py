"""Exact minimum set cover for a batch of instances.

Input format (official make.fun rules for this bounty):
  The grader places one file /input/<id>.in and expects the answer in
  /output/<id>.out.  When /input is absent (local runs), the same format
  is read from stdin and written to stdout.

  Line 1: T                       (1 <= T <= 64)
  Per instance: "U M"             (1 <= U <= 40, 1 <= M <= 64)
  Then M lines: "k e1 e2 ... ek"  (elements in [0, U-1], k may be 0)

Output: T lines, the minimum number of subsets covering {0..U-1},
or -1 when some element belongs to no subset.

Method
------
Subsets are Python int bitmasks (U <= 40 bits).  For each instance:

1. Drop empty and duplicate subsets; if the union is not the whole
   universe the answer is -1.
2. Relabel the elements by increasing degree (number of subsets
   containing them).  Afterwards the lowest set bit of any uncovered
   mask is a most-constrained uncovered element, which makes both the
   branching choice and the packing bound below simple bit tricks.
3. Upper bound: the classic greedy cover (most uncovered elements
   first).  Lower bound: max of ceil(U / largest subset size) and a
   packing bound -- a maximal set of elements no two of which share a
   subset, each of which therefore needs its own subset.  The packing
   is built greedily in degree order and, at shallow search nodes, also
   in reverse degree order, taking the larger of the two.  If the
   bounds meet, that value is the answer.
4. Otherwise an IDA*-style decision search tries k = lower bound,
   lower bound + 1, ... up to upper bound - 1: can k subsets cover?
   It branches on the lowest uncovered element (fewest candidate
   subsets, by the relabelling), prunes with the same lower bound
   applied to the still-uncovered elements, memoises uncovered masks
   already proved uncoverable with a given remaining budget, and, at
   shallow nodes, drops branch candidates whose newly covered set is
   contained in another candidate's.  The first feasible k is
   optimal; if none is feasible the greedy cover was optimal.

Standard library only, no network.
"""

import os
import sys

BIT = tuple(1 << i for i in range(40))


def solve_one(universe_size, masks, degrees):
    """Return the exact minimum cover size for one instance, or -1.

    degrees[e] counts the subsets containing e (counted while parsing;
    duplicates included, which is fine for ordering purposes).
    """
    full = (1 << universe_size) - 1

    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1

    # Unique non-empty subsets, largest first.
    subsets = sorted(set(masks) - {0}, key=int.bit_count, reverse=True)
    if subsets[0] == full:
        return 1
    max_size = subsets[0].bit_count()

    # Relabel elements by increasing degree: new position of an element
    # is its rank in degree order, so the lowest set bit of an uncovered
    # mask is an uncovered element contained in the fewest subsets.
    order = sorted(range(universe_size), key=degrees.__getitem__)
    position = [0] * universe_size
    for rank, element in enumerate(order):
        position[element] = rank
    relabelled = []
    for s in subsets:
        new_mask = 0
        m = s
        while m:
            lsb = m & -m
            new_mask |= BIT[position[lsb.bit_length() - 1]]
            m ^= lsb
        relabelled.append(new_mask)
    # Relabelling preserves subset sizes, so the list is still sorted
    # largest first.
    subsets = relabelled

    # cand[e]: subsets containing e, largest first.
    # conflict[bit]: every element sharing a subset with that element.
    cand = [[] for _ in range(universe_size)]
    conflict = [0] * universe_size
    for s in subsets:
        m = s
        while m:
            lsb = m & -m
            e = lsb.bit_length() - 1
            cand[e].append(s)
            conflict[e] |= s
            m ^= lsb
    cand = [tuple(c) for c in cand]
    conflict_by_bit = {BIT[e]: conflict[e] for e in range(universe_size)}

    # Greedy upper bound.
    uncovered = full
    upper = 0
    while uncovered:
        best_gain = -1
        best = 0
        for s in subsets:
            gain = (s & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best = s
                if gain == max_size:
                    break
        uncovered &= ~best
        upper += 1

    # Packing lower bound at the root, in degree order and in reverse
    # degree order (lowest set bit first, then highest set bit first).
    packing = 0
    rest = full
    while rest:
        packing += 1
        rest &= ~conflict_by_bit[rest & -rest]
    reverse_packing = 0
    rest = full
    while rest:
        reverse_packing += 1
        rest &= ~conflict_by_bit[BIT[rest.bit_length() - 1]]
    if reverse_packing > packing:
        packing = reverse_packing
    lower = (universe_size + max_size - 1) // max_size
    if packing > lower:
        lower = packing
    if lower >= upper:
        return upper

    # Decision search: can `budget` subsets cover `uncovered`?
    failed = {}

    def can_cover(uncovered, budget, cand=cand, conflict=conflict_by_bit,
                  failed=failed, max_size=max_size):
        if not uncovered:
            return True
        if budget <= 0:
            return False
        # Size bound.
        if (uncovered.bit_count() + max_size - 1) // max_size > budget:
            return False
        # Packing bound, with early exit once it exceeds the budget.
        packing = 0
        rest = uncovered
        while rest:
            packing += 1
            if packing > budget:
                return False
            rest &= ~conflict[rest & -rest]
        if budget <= 5:
            # The same packing in reverse degree order often finds one
            # more element; at larger budgets it rarely prunes enough
            # to pay for itself.
            packing = 0
            rest = uncovered
            while rest:
                packing += 1
                if packing > budget:
                    return False
                rest &= ~conflict[1 << (rest.bit_length() - 1)]
        if failed.get(uncovered, -1) >= budget:
            return False
        # Branch on the lowest uncovered element: by the relabelling it
        # is contained in the fewest subsets.
        candidates = cand[(uncovered & -uncovered).bit_length() - 1]
        if budget >= 5 and len(candidates) >= 3:
            # At shallow nodes, drop candidates whose newly covered set
            # is contained in another candidate's, and try the rest in
            # order of decreasing gain.
            pairs = sorted(
                ((s & uncovered, s) for s in candidates),
                key=lambda pair: pair[0].bit_count(), reverse=True)
            kept_gains = []
            kept = []
            for gain_mask, s in pairs:
                dominated = False
                for other in kept_gains:
                    if gain_mask | other == other:
                        dominated = True
                        break
                if not dominated:
                    kept_gains.append(gain_mask)
                    kept.append(s)
            candidates = kept
        for s in candidates:
            if can_cover(uncovered & ~s, budget - 1):
                return True
        if failed.get(uncovered, -1) < budget:
            failed[uncovered] = budget
        return False

    for k in range(lower, upper):
        if can_cover(full, k):
            return k
    return upper


def solve(data):
    """Parse the whole batch (bytes) and return the answer text."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    answers = []
    for _ in range(nums[0]):
        universe_size = nums[pos]
        subset_count = nums[pos + 1]
        pos += 2
        masks = []
        degrees = [0] * universe_size
        for _ in range(subset_count):
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                element = nums[pos]
                pos += 1
                mask |= BIT[element]
                degrees[element] += 1
            masks.append(mask)
        answers.append(str(solve_one(universe_size, masks, degrees)))
    return "\n".join(answers) + "\n"


def main():
    # Grader mode: exactly one /input/<id>.in, answer to /output/<id>.out.
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(result)
    else:
        # Local mode: stdin -> stdout, same format.
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
