# maze-detour-solver-20261218

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/RizQ2023/maze-detour-solver-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/RizQ2023/maze-detour-solver-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A shortest path through a grid maze is Manhattan distance plus twice the
number of steps that walk away from the exit, so this solver minimises the
away steps instead of the distance itself. Away steps are the costly edges
of a 0-1 BFS; the free toward steps are closed over a whole row at a time
with integer bitmasks and guarded doubling shifts that never jump a wall.
Open grids, random walls, rooms and lattices collapse to a handful of row
passes, while corridor mazes where the detour count explodes fall back to a
flat byte-grid BFS, and tiny mazes use a whole-grid bitboard frontier.

## Run it

```sh
python3 -P -s main.py
```

It reads the mazes in `/input/<id>.in` (several mazes separated by one
empty line) and writes one shortest-path length per line to
`/output/<id>.out`, or `-1` where the exit cannot be reached.

---

<sub>Entered on [make.fun](https://make.fun/?ref=mpt45z64&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
