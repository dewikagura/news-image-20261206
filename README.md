[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/dewikagura/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/dewikagura/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The Sunday Ledger — 6 December 2026 in one image

An entry for the make.fun bounty
[Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206)
($100, 50 places paid; deadline 8 December 2026, 07:00 WIB).

## What it is

One dense front-page newspaper image summing up Sunday 6 December 2026:

- **Masthead + big date** — "THE SUNDAY LEDGER", "SUNDAY 6 DECEMBER 2026".
- **By-the-numbers strip** — 45 stories, 12,474,107 Peru voters, 72 killed in
  Nigeria, 50 Congress seats in Ladakh, 19M+ Fortnite finale players,
  2,500+ Mauritius delegates.
- **Hero** — the day's most consequential story: the Israeli strike that
  killed Hamas military chief Nafez Sabih in Gaza, with a flat-vector night
  scene drawn in code.
- **World map** — 10 numbered pins (Gaza, Nigeria, Peru, Mauritius, Ladakh,
  Baidoa, Reko Diq, SE Ukraine, Bondi, London) with leader lines for the
  Europe / Middle East clusters.
- **UTC timeline strip** — the day's six hinge moments, 00:54 to 16:30 UTC.
- **44-story grid** — every story carries a status badge (OFFICIAL /
  CONFIRMED / REPORTED / CLAIM) with a legend.
- **Ladakh seat chart** — Congress 50, Independents 23, BJP 20, National
  Conference 4, of 97 seats.
- **DATE CHECK footer** — what was left out (wrong-date stories) and what is
  not yet proven (Peru count, Eisenkot's coalition, tonight's football and
  NFL results).

Every story in the grid happened or was first reported on 6 December 2026,
checked against AP, Reuters, BBC, The Guardian, NYT, IANS, ONPE and the
Corporate Council on Africa. Events that end after the build (Spurs–Arsenal,
NFL Sunday games, the Peru count, Eisenkot's midnight deadline) are shown as
scheduled or under way — never with an invented result. No photos, no
AI-generated imagery: everything is drawn in code.

## Run it

```sh
python3 main.py
```

Writes one image to `output/entry.png` (or `/output/entry.png` when that
directory exists). Exactly 1024×1024 px, PNG, under 1 MiB. No network at
runtime; the program runs twice and both runs write byte-identical output
(verified by sha256). Requires Pillow; if Pillow is unavailable the program
falls back to the reference render bundled in `assets/entry.png`, which is
byte-identical to what the drawing code produces.

## Files

- `main.py` — the entrypoint: draws the page and writes the PNG.
- `assets/entry.png` — reference render, byte-identical to `main.py` output.
- `output/entry.png` — generated output (not committed).
