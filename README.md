# shortest-path-blitz-fastest-solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/vivekanope123/shortest-path-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/vivekanope123/shortest-path-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast single-source shortest path solver for large sparse directed graphs with non-negative integer weights: exact minimum total weight per query, or -1 when unreachable.

## How it works

- Reads one case from `/input/<id>.in`, writes answers to `/output/<id>.out` (file I/O only; stdin/stdout are not used).
- CSR adjacency built with two counting passes over the edge list (no per-edge tuples).
- One Dijkstra per distinct source, queries grouped by source then target, repeated `(s, t)` pairs answered from a single run, and the search stops as soon as that source's targets have all settled.
- Heap Dijkstra runs on packed single ints — key `(dist << 15) | node` — so the heap compares ints, not tuples; generation-stamped distance arrays are reused across sources instead of fresh lists.
- When every weight is at most 2 (the many-ties test), Dial's algorithm with a circular bucket queue replaces the heap entirely.
- Exact Python integers throughout: path totals can pass 2^53, so no floats anywhere.

## Local check

On the kit's public examples all four cases match the reference outputs, and the practice case runs in ~115 ms wall (Python 3.13 start included) on this machine — about 9x faster than a plain dict-based reference Dijkstra on the same case. The solver was also verified exact against an independent Dijkstra oracle on 24 random cases (zero weights, parallel edges, self-loops, chains with 10^11–10^12 weights, repeated query pairs, no-edge graphs, single node).

## Run it

```sh
python3.13 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=9mfqd80q&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
