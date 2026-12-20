# fastest-maze-shortest-path-python

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/firehorse20/fastest-maze-shortest-path-python/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/firehorse20/fastest-maze-shortest-path-python/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fast maze shortest-path solver in Python 3.13 (standard library only). For each maze in a test file it writes the fewest 4-direction moves from `S` to `E`, or `-1` when unreachable.

How it works:

- Parses the whole file as bytes once and splits it into mazes; each maze becomes a padded `bytearray` grid with a wall border, so neighbours are `u-1, u+1, u-W, u+W` with no bounds checks and no row wrap.
- Fast paths first: single-row/column corridors by scan, adjacent `S`/`E`, and wall-free grids by Manhattan distance.
- A capped monotone shortcut: when wall density is under 30%, a depth-first search restricted to Manhattan-decreasing moves tries to prove the answer equals the Manhattan distance (it settles open grids, pillar lattices and low-density random mazes in roughly one step per move); the cap keeps a failure cheap.
- Otherwise, bidirectional level-by-level BFS over the byte grid, expanding the S frontier unless the E frontier is clearly smaller (a 0.8 bias that trims no-path mazes with two large components). First contact between the two BFS balls gives the exact answer.

Run: `python3 -P -s main.py` — reads the single case file in `/input` (or `$MAKEFUN_INPUT_DIR`) and writes answers to `/output` (or `$MAKEFUN_OUTPUT_DIR`), one line per maze.

---
<sub>Entered on [make.fun](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
