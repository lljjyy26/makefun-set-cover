# makefun-set-cover

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/lljjyy26/makefun-set-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/lljjyy26/makefun-set-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact minimum set cover for batches of instances (T up to 64, universe up to
40 elements, up to 64 subsets each), written for make.fun's "Set Cover Blitz:
Minimum Subsets in Least CPU" bounty. Subsets are integer bitmasks and the
elements are relabelled by increasing degree, so the lowest uncovered bit is
always a most-constrained element. A greedy cover gives an upper bound, a
packing bound (elements no two of which share a subset) plus a size bound
give a lower bound, and when the bounds do not meet an IDA*-style decision
search — branching on that element, with lower-bound pruning, memoisation,
and dominated-candidate removal at shallow nodes — proves the exact optimum.
Python standard library only, no network.

## Run it

On the grader, `main.py` reads the single `/input/<id>.in` file and writes
`/output/<id>.out`, one answer per line (the minimum number of subsets, or
`-1` when no cover exists). Locally, with no `/input` directory, the same
format is read from stdin and written to stdout:

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
