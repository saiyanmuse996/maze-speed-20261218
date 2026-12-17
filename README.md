# maze-speed-20261218

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/saiyanmuse996/maze-speed-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/saiyanmuse996/maze-speed-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Shortest path through grid mazes in Python: one answer line per maze,
the fewest 4-directional moves from `S` to `E`, or `-1` when no path
exists. No single search is fastest on every maze shape, so the solver
picks per maze: Manhattan distance when there are no walls; a
breadth-first search over the whole grid held in one Python integer
(one bit per cell, each level a few big-integer shifts in C) for open
grids, pillar lattices and sparse random walls, with a level budget
that falls back to a cell search if the path winds longer than the
wall share predicted; a plain bytearray BFS for dense perfect mazes
and serpentines; and a bidirectional bytearray BFS, always expanding
the smaller frontier, for everything in between. The bytearray
searches keep the newline byte in the row stride, so left/right moves
can never wrap, and pad a wall row at each end to drop bounds checks.

Reads `/input/<id>.in`, writes `/output/<id>.out` (the
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` variables when set).

## Run it

```sh
python3 main.py < sample.txt
```

With no input directory mounted it reads standard input and prints one
answer per maze, for local testing; the grader mounts `/input` and
`/output`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
