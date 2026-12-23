# u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8
[![make.fun competition](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Joppy26/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Joppy26/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Bounty: https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8

Decodes a run-length line such as `a3b2c1` into `aaabbc`, ranked by least
CPU time. The program avoids regular expressions entirely, since loading
that module costs more than the decode itself. Two C-level
`bytes.translate` passes separate the input: one deletes the digits and
maps each letter to an index, the other turns letters into spaces so
`split()` yields the count strings. On large inputs those strings go
through a dict preloaded with the one-digit counts (multi-digit counts
are parsed once and cached), and runs of up to 15 copies of each letter
are prebuilt, so the list comprehension mostly does lookups instead of
an `int` parse and a bytes multiplication per pair. Small inputs skip
both caches and use `map(int)` plus direct multiplication. One `join`
builds the answer, and raw `os` calls handle the file reading and
writing.

## Run

Put one `.in` file in the input directory, then:

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

The decoded string plus one LF is written to the same-stem `.out` file in
the output directory. Both environment variables fall back to `/input` and
`/output` when unset. Python 3.13, standard library only.
