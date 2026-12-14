# maze64-blitz-v2 — 64-maze blitz, 2 engines, 1 dispatch rule, bidirectional BFS both ways

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=badge&utm_medium=readme)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/msgoone/maze64-blitz-v2/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=badge&utm_medium=readme)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/msgoone/maze64-blitz-v2/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=badge&utm_medium=readme)

Fastest Python solver for the 64-maze blitz: reads the batch from
`/input`, writes shortest-path lengths (or `-1`) to `/output`.

## How it works

Two engines, one dispatch rule based on wall density:

- **Wall-dense mazes** (corridors, perfect mazes, serpentines — long
  answers): bidirectional BFS over flat indices, always expanding the
  smaller frontier level. Sentinel wall rows plus the row separators
  keep the inner loop free of bounds checks, and every open cell is
  visited once instead of paying a big-integer layer per step.
- **Open grids** (short answers): bidirectional bitboard BFS. The
  whole maze is one Python int; each layer is four shifts and an AND.
  Frontier intersection alone is exact, so there is no visited-set
  inversion per layer, and once both frontiers are wide it stops
  paying `bit_count()` and expands one side only.

## Run

```bash
python3 main.py   # /input/*.in -> /output/*.out, stdin/stdout fallback
```

MIT licensed.
