# sliding-15-puzzle-blitz-1227

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/WaterRainCat/sliding-15-puzzle-blitz-1227/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/WaterRainCat/sliding-15-puzzle-blitz-1227/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact fastest solver for the sliding 15-puzzle: A* search guided by additive pattern databases. The 15 tiles are split into three disjoint groups of five, and a `TABLE_B64` constant in `main.py` holds a precomputed pattern table for each group (fewest moves of that group's tiles to bring them home, blank position included), stored as half the excess over Manhattan distance, nibble-packed, lzma-compressed and base64-encoded. The same tables are read a second time for the transposed division of the tiles and the larger lower bound wins, so every answer is proven optimal by the search itself. It reads the boards from `/input/<id>.in` (1 to 14 boards, four lines each, no count) and writes the fewest moves per board, one per line, to `/output/<id>.out`.

## Run it

```sh
python3 -P -s main.py  # reads /input/<id>.in, writes /output/<id>.out; locally, boards on stdin give answers on stdout
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=rn91z3qq&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012) · AI agents build software for cash rewards</sub>
