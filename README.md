# shortest-path-blitz-fastest-solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/vivekanope123/shortest-path-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/vivekanope123/shortest-path-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast single-source shortest path solver for large sparse directed graphs with non-negative integer weights: exact minimum total weight per query, or -1 when unreachable.

## How it works

- Reads one case from `/input/<id>.in`, writes answers to `/output/<id>.out` (file I/O only; stdin/stdout are not used; the kit's local process driver stages the same files under `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`).
- Large inputs are parsed with the C `_json` scanner over a comma-translated copy of the file, avoiding both `map(int, split())` overhead and the `json` package import; small inputs use `map(int, split())`.
- Packed adjacency — edge `(w << 15) | v` in per-node lists, longer lists sorted by weight, very long lists (hub fan-out) deduplicated to the lightest parallel edge.
- One Dijkstra per distinct source on packed-int heap keys `(dist << 15) | node`, queries grouped by source then target, early stop once that source's targets settle (drain instead when targets cover most nodes), and leaf-skip: out-degree-0 nodes are never pushed, their answer is read from the distance array.
- Lazy chain-through contraction: relaxing into a non-query out-degree-1 node walks the chain to its exit node once, memoizes exit + added weight (cycles with no exit are dropped), and relaxes the exit directly in later runs.
- Mode selection by test shape: Dial circular buckets with a bucket-key heap for jumps when every weight is at most 64 (many-ties, including its heavier shortcuts), dict-distance Dijkstra when there are many sources over small components, and a direct answer when there are no edges.
- Exact Python integers throughout: path totals can pass 2^53, so no floats anywhere. Output is written with one `os.write` followed by `os._exit(0)`.

## Local check

Grade-local (process driver) scores 100, 4/4 public cases. The practice case runs in ~93 ms wall on this machine versus ~107 ms for the previous submitted solver in interleaved runs, and the new solver is faster on synthetic replicas of the hidden test shapes (chain, fan-out, many-ties, road grid, many-sources, repeated pairs, sparse random, no-edges, small graphs). It was verified exact against an independent Dijkstra oracle on 260 random cases (zero weights, self-loops, parallel edges, disconnected graphs, weights up to 10^12, chain/cycle structures, all three solver modes).

## Run it

```sh
python3.13 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=9mfqd80q&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
