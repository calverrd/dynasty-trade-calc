# Lab 61 — the calculator's ungraded rules (Dec 13 2026)

**Status:**
- **R44 (team types):** done; result below.
- **R42 (strategy-tag cut points):** not run. Its inputs have to be rebuilt first (PLAN.md).
- **R43 (trade card weights):** logs forward from now; first grade June 2027.

## R44 — team types (`teamArchetype`, NUMBERS.md N94)
**Files:**
- **Plan:** `PLAN.md`, its R44 section and three amendments. Each was filed before any real season was read.
- **Runner:** `r44.mjs` (GitHub Actions, `lab-runs.yml`, input `r44`); its self-test is in `r44_selftest_out.txt`.
- **Output:** `r44_out.txt`, copied from the run log (run #2, commit ca26f6d, Dec 13). Pooled numbers only.
- **What it runs:** the page's own `teamArchetype` and `solveLineup`, read verbatim from index.html; records from the
  page's own `rebuildRecords` (po_core).

**Data:**
- **Seasons:** every finished season the built-in leagues' `previous_league_id` chains reach: 2023–2025, 10
  league-seasons, 156 team-seasons. The chains start in 2023; DynastyProcess's values go back to 2020, so the data
  limit is the leagues' own history (house rule 5).
- **Labels:** 1,092 pooled, after each of Weeks 4–10.
- **Values:** DynastyProcess dynasty values (the page's dynasty path); the first snapshot used is Sep 1 2023.

**Checks:**
- **Step 0:** the page's records matched Sleeper's season wins for 156 of 156 team-seasons.
- **IR and taxi:** Sleeper's matchup rosters hold 149 of 151 players on IR and 194 of 194 on taxi at season's end. So
  a matchup roster is every rostered player, the same set the page's dynasty lineup path counts. This was the open
  question in Gemini's review.

**The shipped lines** (pooled after Weeks 4–10):

| Label | Labels (team-seasons) | Right |
|---|---|---|
| Contender | 509 (100) | 88.0% finished top half |
| Rebuild | 338 (73) | 96.7%: 95.0% finished bottom half; the value share rose for 58.6% |
| Retool | 245 | 33.1% finished top half |

Week 1 (lineup rules only, reported): Contenders 80.8% top half, Rebuilds 86.5% right.

**Each line moved, against the shipped one:**

| Move | Right | Points (95%, by team-season) | Labels | Pass rule |
|---|---|---|---|---|
| Contender 58% → 55% | 84.2% | −3.8 (−5.8 to −2.1) | 109% | keep |
| Contender 58% → 61% | 91.0% | +3.0 (1.3 to 5.0) | 92% | keep (under the 5-point bar) |
| Contender 50% → 44% | 87.9% | −0.1 (−0.6 to 0.1) | 101% | keep |
| Contender 50% → 53% | 88.9% | +0.9 (−0.1 to 2.2) | 94% | keep |
| Rebuild 36% → 33% | 97.4% | +0.7 (−0.1 to 1.7) | 92% | keep |
| Rebuild 36% → 39% | 95.8% | −1.0 (−2.0 to −0.2) | 105% | keep |
| Rebuild 42% → 39% | 96.8% | +0.1 (−0.5 to 0.8) | 93% | keep |
| Rebuild 42% → 45% | 96.9% | +0.2 (0.0 to 0.4) | 106% | keep |

**Result:** no move passes (5+ points better, interval above 0, 80%+ as many labels). All four lines stay.

**Audit:** Gemini's cold audit of the run and this write-up (Dec 13) found no data, privacy or arithmetic errors, and
agreed with keeping all four lines. On Retools finishing in the top half only 33% of the time, its reading is that the
lines are uneven by design: Contender starts at 58% (or 50% with a top-quarter lineup) and Rebuild at 36% (or 42%
with a bottom-35% lineup), so most of the band just under .500 falls to Retool, and Contenders outnumber Rebuilds 509
to 338.

**Reading:**
- **The 58% line is the one that matters.** 55% is clearly worse. 61% is better by 3 points, but it labels 8% fewer
  teams and stays under the bar set before the run.
- **The other lines barely move anything.** The 50% move down changed 3 labels.
- **Rebuild's "right" isn't lenient in practice:** bottom half alone is 95.0%. The value-rising half adds little,
  and a Rebuild's share of league value rose for only 58.6%.
- **Retool teams finish top half only a third of the time.** Reported, not tested: the plan grades Contender and
  Rebuild only.

## Where I'd look hardest for my own error
- **10 league-seasons from the owner's own leagues:** these aren't a sample of Sleeper. Teams in one league-season
  share a standings table; the by-league-season intervals (in the output) are close to the by-team-season ones.
- **The lineup leg:** it uses DynastyProcess dynasty values. Live, the page switches to FantasyCalc redraft values
  once they load, so the in-season rule can label a few teams differently.
- **Pooled checkpoints:** "top half" is easier to call at Week 10 than at Week 4, for every line alike, so it can't
  favour one move. Each week's shipped rates are in the output.
