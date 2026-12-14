# Lab 61 — the calculator's ungraded rules (Dec 13 2026)

**Status:**
- **R44 (team types):** done; result below.
- **R42 (strategy-tag cut points):** not run. Its inputs have to be rebuilt first (PLAN.md).
- **R43 (trade card weights):** the weekly log and its replay are built (below); first grade June 2027.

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

## R43 — the trade-card log (built Dec 13; grading from June 2027)
**Files:**
- **Spec:** `PLAN.md`, "R43 logging spec", filed (commit 7832bbb) before the logger existed, and its amendment after
  Gemini's audit (Dec 13), filed before any trade was logged.
- **The logger:** `scripts/log/card_log.mjs`, called by the weekly prediction log (`scripts/log/page_log.mjs`,
  `pred-log.yml`). It runs every week: January and September–December with the rest of the log, February–August on
  its own (`CARDS_ONLY`).
- **The replay:** `scripts/log/card_replay.mjs`, for the grade: a logged side's points, score and call from its raw
  inputs under any weights.
- **The self-test:** `tests/site/check_card_log.mjs`, also a step of `site-checks.yml`.

**What it records:** for every two-team trade of each built-in league's last 14 days (NUMBERS.md N101):
- the card's call for both teams, read on the rosters as before the trade;
- the score, the points by category, and the four reads;
- every asset's KTC, FantasyCalc and Blend value that day;
- the raw inputs behind the points, so a reweighting can be recomputed exactly (points by category can't be
  rescaled: value and 2-year value are squeezed, several lines are clamped or capped);
- per league: the value source, blend weight, fair range and each source's value adjustment, and which of the card's
  data were loaded (`ready`).

It writes no league, team, user or roster identifiers. A trade is known by the trade log's one-way code. A trade in two
runs' windows is logged twice; the grader keeps its earliest record.

**The undo:** the page's rosters are today's. For each trade the two teams get back what they had before it: each
team's players minus what it received plus what it sent, the ownership map, the IR and taxi lists (a moved player keeps
the status he has now, a stand-in: his status on the sender isn't kept anywhere), and the active and IR counts (the
card's open roster spots read them). The roster-keyed caches are cleared before and after. Everything is put back
after the read.

**The data the card reads:** the log waits (up to 45 seconds a league) for the files that load on their own: Year 2–3
odds, the four prospect models, the pick odds, the injury list, and the league's matchups (the This season scale). It
also waits for the age-curves file (the sell table and next-year odds), which the card's points don't read: its 2-year
value uses the page's own age table. A file that answered but didn't take (a stale depth chart) settles at once. The
page turns a failed matchup fetch into an empty week, so `ready.scaleWeeks` records the weeks of scores behind the This
season scale (0 = the starter-count fallback).

**The page change:** the card's dry mode also returns the Market and This season reads and the raw inputs (assignments
only; nothing on the page reads them). Checked against the page before the R43 work (8b73b1f) on 30 calculator states
at 1280 and 390, captured one right after the other: page text and pixels identical (60 of 60).

**Self-test** (23 checks, all passed; made-up league and trades):
- **Which trades:** the right four are logged; the 3-team, already-drafted-pick and older trades are skipped and
  counted. A failed trade is never loaded.
- **The undo:** without it, trades whose rosters show the trade done fail the page's ownership check; with it every
  trade reads both teams. A received player put on taxi and one put on IR move back with their status, and the
  active and IR counts match counts worked out from the fixture's own rosters.
- **The calls:** equal to the page's own `ideaCard`, and each is the card's label for its score.
- **Restored:** every piece of page state is put back exactly, IR / taxi lists and counts included.
- **The replay:** at the page's weights it gives every logged side's score and call from the rounded raw inputs, and
  equals the page exactly (points by category, score, call) on 960 sides of 480 made-up trades. The made-up trades
  reach every branch of the card's arithmetic and every team type; every one of the replay's 38 weights changes a
  score when moved by half, but the one that can't (the neutral read's This season weight: no team context means no
  This season line).
- **Injected:** a stale depth chart, Year 2–3 odds that didn't take, and matchups that never answer are flagged, the
  wait runs out, and the cards are still logged. Matchups that answer with no scores read as there, `scaleWeeks` 0
  flags it, and the logged scale is the starter-count fallback.
- **Private:** nothing identifying is written.
- **Negative controls**, each run once and each failing the self-test: no change to the active count; IR / taxi status
  left behind; caches not cleared; a replay weight off (2 to 2.5); a raw input missing; the transaction id kept; no
  restore; no undo; no wait for the data.

**Also run locally:** the whole weekly log in cards-only mode, with the built-in leagues pointed at the made-up league.
All four leagues logged their trades with every data flag true, the page check was clean, the replay matched all 24
sides, and the file held no ids, names or raw transaction ids.

## Where I'd look hardest for my own error
- **10 league-seasons from the owner's own leagues:** these aren't a sample of Sleeper. Teams in one league-season
  share a standings table; the by-league-season intervals (in the output) are close to the by-team-season ones.
- **The lineup leg:** it uses DynastyProcess dynasty values. Live, the page switches to FantasyCalc redraft values
  once they load, so the in-season rule can label a few teams differently.
- **Pooled checkpoints:** "top half" is easier to call at Week 10 than at Week 4, for every line alike, so it can't
  favour one move. Each week's shipped rates are in the output.
- **R43's undo is one trade deep:** it reverses only the trade being read, on today's rosters. Other moves those two
  teams made since (within 14 days) stay in, so the card reads a roster that's close to, not exactly, the one at the
  trade. A player traded on to a third team since stays on that team's roster too. Values are the logging day's; the
  earliest record of a trade is within 7 days of it when every run happens.
- **IR and taxi status is a stand-in:** a moved player is given back with the status he has now. A player a team put on
  IR after receiving him counts as on IR for the sender too.
- **R43 and the page's other caches:** the undo clears the roster-keyed caches it found (team strength, free agents,
  waiver levels, team types). A cache keyed on something else that also reads rosters would be missed; the log reads
  the cards last for each league, and the page is reloaded before the next league and before the page check.
- **The replay is a copy of the page's arithmetic:** it is checked against the page on 480 made-up trades, not on every
  combination. A change to the card that isn't copied into the replay turns the site checks red only if the made-up
  trades reach it; every branch is reached today.
