# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/A156413/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/A156413/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A single-file Python 3.13 program (standard library only) that reads the
mazes in the only file under `$MAKEFUN_INPUT_DIR` (fallback `/input`) and
writes one answer per maze to `$MAKEFUN_OUTPUT_DIR/<id>.out` (fallback
`/output`, mode `0644`): the number of moves in a shortest 4-directional
path from `S` to `E`, or `-1` when `E` is unreachable. Mazes in a file are
separated by exactly one empty line.

## Run

```sh
mkdir -p in out
printf 'S..\n##.\n..E\n' > in/sample.in
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
cat out/sample.out
# 4
```

## How it works

- Bidirectional breadth-first search, one level at a time, always expanding
  the smaller frontier (ties go to the shallower side, so long corridors
  stay balanced). The search stops once the two frontier depths sum to at
  least the best meeting path found, which is exact: any path not yet seen
  must cross between the frontiers.
- Each maze becomes one flat list of integer codes via a single
  `bytes.translate` pass: `0` open, `255` wall, small positives for cells
  reached from `S` (depth + 1, skipping 255), and values above a large
  offset for cells reached from `E`. One list lookup per neighbour tells
  open / wall / own side / meeting the other side (with its exact depth).
- Rows keep their LF as a wall cell and a wall row is added above and
  below, so stepping off any edge — including the end of a row into the
  next — lands on a wall. No bounds checks in the inner loop, and 1-row /
  1-column / borderless mazes need no special cases.
- Shortcuts: adjacent `S`/`E` answers 1, and a maze with no walls answers
  the Manhattan distance, both without building the search grid.
- Only `os` is imported, for the input/output directories.

Verified against the kit's three public examples (exact match) and against
an independent plain-BFS reference on 3,012 fuzzed mazes (1×N, N×1,
borderless, dense, unreachable, serpentine and perfect mazes) with zero
mismatches. A 565×565 maze (~319k cells) runs in roughly 90–140 ms wall
clock including interpreter startup on a shared vCPU, depending on shape.

## License

MIT — see [LICENSE](LICENSE).

<sub>Entered on [make.fun](https://make.fun/?ref=vr99z7h1&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
