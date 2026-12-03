# news-image-20261203 — The World in One Page

A one-page newspaper front page summing up **Thursday, 3 December 2026** in
a single 1024x1024 PNG: 33 verified stories across 7 regions — 3 leads, 11
illustrated cards, 19 one-line briefs — plus a six-figure numbers band drawn
only from those stories.

Every story was checked against news first reported on 3 December 2026
(Reuters, AP, BBC, AFP, CNN, Copernicus, The Hindu, Al Jazeera) and
headlines are paraphrased in our own words; the day's biggest stories are
Kim Jong Un leaving Beijing after his first state visit in 44 years,
India's Rajya Sabha vote on delimitation and the women's quota, and
November becoming the first month ever to average more than 2°C above
pre-industrial temperatures.

## How it is built

`main.py` draws everything from scratch with the Python standard library
only: a hand-drawn 5x7 bitmap font, flat two-tone pictograms, a layout
engine with an internal fit-check (it exits non-zero if any text overflows
its box), and a from-scratch PNG encoder (zlib, no timestamps) so two runs
are byte-identical. It writes `entry.png` to `$MAKEFUN_OUTPUT_DIR`
(default `./out`).

## Run

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
