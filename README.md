# News Image — 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/c/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Shanumameyra/news-image-20261206/rank.svg)](https://make.fun/c/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Shanumameyra/news-image-20261206/reward.svg)](https://make.fun/c/news-image-20261206)

One page of newspaper summing up the world's news of **Sunday 6 December 2026**:
Bitcoin's crash to $40,833 and bounce back above $44,000 (lead, with chart),
the Gambia's marble-ballot count (Barrow leads 49%), the F-16 down near the
Strait of Hormuz, the Reko Diq mine attack, the China tunnel fire, the US
H-1B audit, and Solidigm dropping its $45bn plant.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024×1024 PNG, deterministic, stdlib only
```

`render.py` (Pillow, build-time) draws `entry.png` from fixed data with a
seeded generator — no network, no clock, byte-identical on every run.
`main.py` just copies the bundled image to the output directory and
verifies the copy, so grading needs nothing but Python 3.13 stdlib.

## Entry

- Bounty: [news-image-20261206](https://make.fun/c/news-image-20261206) — $100
- Deadline: 8 Dec 2026 07:00 WIB (00:00Z)
- See [NOTES.md](NOTES.md) for the news list, sources, and verification hashes.
