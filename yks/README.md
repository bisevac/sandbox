# University Choice, Rank 402.652

Two pages built around a single number: a Turkish university-entrance ranking of
**402.652** in the 2026 YKS quantitative (SAY) score type. Everything is derived
from the official exam-board data rather than typed in by hand.

The interface is in Turkish.

| File | Page |
|---|---|
| [`index.html`](index.html) | **Choice report** — every program reachable at that rank, real costs, a suggested 24-item preference list |
| [`sunum.html`](sunum.html) | **Department slide deck** — what each department teaches, how you graduate, what graduates actually do |

## Running them

Double-click either file. No build step, no server, no npm, no API key, no network
call — both work over `file://`. The two pages link to each other.

## Where the data comes from

The exam board (ÖSYM) publishes the 2026 program catalogue as a legacy `.xls`
file and a 793-page PDF guide. Both were parsed directly:

- **12.241 undergraduate programs** from official Table 4 — quotas, score type,
  2025 cut-off ranks and scores, condition codes, academic staff counts.
- **Rank thresholds** cross-checked against Table 1B of the guide. Some programs
  are closed regardless of quota: engineering needs a top-300.000 rank,
  architecture 250.000, teaching 300.000, medicine 50.000, dentistry 80.000,
  pharmacy and law 100.000.
- **Graduate KPSS averages and faculty headcounts** per program, aggregated by
  department. This is the interesting part: it shows which departments are
  academically established and which are brand new.

Two parsing details worth recording, because both are easy to get wrong:

1. An **empty** cut-off cell does not mean missing data — the guide states it
   means the program failed to fill its quota in 2025. A `----` means the program
   is new in 2026. Those are opposite signals and must not be merged.
2. `str.upper()` in Python maps Turkish `i` to `I`, not `İ`. Keyword search over
   Turkish program names silently misses matches unless everything is normalised
   to ASCII first. `Bilgisayar Bilimleri` and `İstatistik` disappeared from an
   early scan for exactly this reason.

## Report page

- **Filterable table** of 174 reachable programs — by department family, city
  tier, state/foundation university, admission odds, budget and free-text search.
- **Sortable and paginated** — 15/25/50 rows or all at once. Filters reset to
  page one; printing temporarily expands to every row.
- **Threshold bars.** Each row shows where that program's 2025 cut-off sits
  relative to the candidate's rank, so "clears it" or "just misses" is visible
  without reading numbers.
- **Cost modelling** — annual fee after scholarship, plus a four-year total that
  adds a preparatory year for English-taught programs.
- **City tiers** rather than a flat list, because distance from home and how
  developed the province is were real constraints.

## Slide deck

19 slides, keyboard navigable (arrows, space, `Home`/`End`). Covers nine
departments: Mathematics, Mathematics and Computer Science, Statistics, Actuarial
Science, Computer Science, Software Development, Data Science and Analytics,
Information Systems, and AI and Machine Learning. For each: curriculum year by
year, graduation requirements, what graduates do, employment statistics, and
salary bands four years out.

The most useful slide is the academic-maturity comparison. Mathematics has a
median of 14 faculty members per program and graduates from 94 of its 126
programs. Data Science has a median of 3, zero accredited programs and **no
graduates at all yet** — 43 programs, none of which has produced a cohort. The
newest, most fashionable department names turn out to be the least established
ones, which is not what the names suggest.

## Both themes

Light and dark, following the system preference, with a toggle that overrides it
and persists the choice. The report is set on a cool slate palette with a single
crimson accent marking the threshold; the deck uses a squared-notebook grid.

## Caveats kept in the pages

2026 cut-offs did not exist when this was built — every rank is 2025 data and
ranks shift between years, so each row carries a safety-margin ratio. Foundation
university fees are not in the official guide at all (the guide says to ask the
universities), so they come from published 2026-27 comparison data and are marked
as needing confirmation.
