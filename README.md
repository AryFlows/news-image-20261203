# Frost Front Page — news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/AryFlows/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard)
[![reward](https://make.fun/badge/news-image-20261203/AryFlows/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

A one-image newspaper front page summing up the world news of **Thursday,
3 December 2026**: 24 verified stories across 6 regions, each naming its
source on the page. The lead story is Kim Jong Un ending his China state
visit in Tianjin; the front page also covers November breaking the 2°C
barrier, the Gaza winter storm, Nvidia's Senate hearing, and a 18-story
briefing grouped by region.

## How it works

- `entry.png` — the pre-rendered 1024×1024 front page (PIL + DejaVu,
  rendered by `render.py` at build time).
- `render.py` — deterministic render script: story data, layout, flat
  illustrations, and text-overflow assertions. Re-running it reproduces
  `entry.png` byte for byte.
- `main.ts` — Node stdlib runner: copies `entry.png` to the output
  directory and validates format, dimensions, and size against the gates.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

This writes `out/entry.png`. To re-render the artwork from source:
`python3 render.py` (requires Pillow).
