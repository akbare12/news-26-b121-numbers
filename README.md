# The World in One Page — 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b121-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b121-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up world news on **Thursday 26 November 2026**:
50 stories across 10 regions.

## The three biggest stories

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather
   postponement in the parade's 100-year history, pushed to Saturday
   28 Nov after a huge East Coast storm (gusts to 60 mph).
2. **Hormuz: IRGC claims two tankers hit by mines** — one a supertanker
   carrying over 2 million barrels; the claim is unverified.
3. **Trump tariffs: global markets rebound** — STOXX 600 +1.6% as the
   new salvo is judged milder than feared.

## Inside the image

- **DATE CHECK** — seven stories deliberately excluded because they are
  not 26 November news (COP31 failed 22 Nov, Shenzhou-24 launched
  25 Nov, the Cairo tanker fire, the Cartagena hostages freed 25 Nov,
  the Australia–Solomon pact 25 Nov, UK energy prices +26% announced
  25 Nov, Huawei convicted 24 Nov).
- **ALSO TODAY** — 37 more stories in three columns.
- **THE DAY IN DETAIL** — 10 cards: Gaza, Kyiv, Bogor (13 dead,
  13 missing), Netanyahu, North Korea, SpaceX, UK migration, Russia,
  Bangkok, Germany.
- **WHERE IT HAPPENED** — schematic world map with 10 places, plus a
  **THURSDAY, IN ORDER** timeline.

Tags: **[C]** confirmed · **[R]** reported · **[CL]** claim.

## How it is built

`gen.py` renders `entry.png` (1024×1024, under 1 MiB) with Pillow at
build time and asserts the layout: every text block fits its box,
every map dot sits on land, dots are at least 18 px apart, and no
label is covered by a dot. `main.py` is standard-library only: it
copies the committed `entry.png` into `MAKEFUN_OUTPUT_DIR`. Run it with:

```sh
python3 main.py
```

Sources: Reuters, AP, BBC, CNN, UKMTO, ONS, KCNA, FCC, Copernicus,
UN News — all verified against 26 November 2026 reporting.
