# Fable's read of the one-QB top-two-picks finding (Dec 24 2026)

Fable's own code behind "Fable's read" in `../PLAN.md`: points over a replacement by rookie-draft slot rebuilt from nflverse, the calculator ported from `index.html`'s `evalValues`, and the cuts it was asked for.
**No script computes or prints a result of a 2024, 2025 or 2026 rookie class:** `t2lib.worth()` refuses a class after 2023. The 2024 class appears once (`t2c.py`), as June 2024 expert ranks, which are prices.

Set `RAW` (nflverse `stats_player_week_2005.csv` to `_2025.csv` and `draft_picks.csv`) and `DP` (a clone of github.com/dynastyprocess/data with its history). Run each with `python3 -I` from this folder.

| Script | What it prints (`out/`) |
|---|---|
| `t2lib.py`, `dpv.py`, `paths.py` | libraries: scoring, replacement level, points, market orders; the value history; where things are |
| `t2a.py` | this lab's "as they fell" table and the 26 men, rebuilt |
| `t2b.py` | slot prices, smooth curve, even trades; best men out, Years 1-5, other lineups, older classes, premiums, the roster spot, one trade |
| `t2b_fn.py` | `t2b.py`'s helper functions alone, cut out so `t2c.py` and `t2d.py` can reuse them |
| `t2c.py` | picks before the draft against the men in June, break-even prices, superflex against one QB |
| `t2d.py` | trade value one and two years on, classes 2019-2023 |
| `t2e.py` | KTC value by rank, the 1.01 and 1.02 apart, all 19 classes |

Resampled figures use fixed seeds, so a rerun prints the same numbers. Not stamped by `../../../stamp.py`: these are a review's checks, not a filed test.
