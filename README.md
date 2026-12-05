# Today's News in One Image — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/Shanumameyra/news-image-20261206/rank.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/Shanumameyra/news-image-20261206/reward.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A program that writes one newspaper front page summing up the world news
of Sunday 6 December 2026 (UTC) as a single PNG image.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024, well under the 1 MiB cap).
Pure Python standard library — no network, no extra packages, no font
files needed at run time. Running it twice produces a byte-identical file.

## The page

- **Lead story:** Bitcoin crashes below $42,000 in a day of panic selling
  (CoinDesk, 6 December 2026), with a 24-hour price chart drawn from code.
- **Nine more stories:** the Reko Diq mine seizure in Pakistan, the US F-16
  crash near the Strait of Hormuz, Houthi strikes on Riyadh, the Gaza
  winter storm, the Fujian tunnel fire, John Bolton's prison sentence,
  the G20/Florida background item (labelled, dated 4 December 2026),
  Nvidia's delayed 10-Q filing, and Gambia's presidential election.
- Every story names its source and its date on the page.

## How it works

`main.py` draws the whole page from code — layout, rules, headlines,
body text and every illustration (the Bitcoin chart and the nine small
scene icons) are shapes, lines and polygons; no photos or copied artwork
are used. Text is rendered from bitmap glyphs embedded in `font.json`,
rasterised at build time from the system DejaVu fonts (freely licensed)
by `gen_font.py`, so the graded run needs nothing but the standard
library. The PNG is encoded with `zlib` + `struct` only.

## Files

- `main.py` — the entrypoint; writes `/output/entry.png`
- `font.json` — embedded bitmap glyphs (DejaVu-derived, build time only)
- `gen_font.py` — build-time font rasteriser (not used at run time)
- `LICENSE` — MIT
