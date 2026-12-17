# Futoshiki Blitz — Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Meledak666/futoshiki/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Meledak666/futoshiki/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

`main.py` (Python 3.13, standard library only) reads a batch of Futoshiki
puzzles from `/input/<id>.in` and writes the solved grids to
`/output/<id>.out`. Run by hand, it also reads standard input and writes
standard output.

## Approach

Each cell's possible values are a bitmask. A work queue propagates every
domain shrink: a singleton value leaves its row and column, and each
inequality trims the smaller cell below the larger cell's maximum and the
larger cell above the smaller cell's minimum. When the queue drains, only
the rows and columns touched since the last scan are checked for hidden
singles (a value that fits in exactly one cell of the unit, found with a
bitwise once/twice sweep), and a unit missing a value fails immediately.
Search branches on the cell with the fewest remaining values, ties broken
by inequality degree, trying larger values first; domains are copied per
branch. Geometry (peers, units) is cached per grid size, and all mask
tables are precomputed, so the hot loops are plain integer operations.
