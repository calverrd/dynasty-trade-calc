# Lab 59: the page's own playoff odds in division leagues (J8, Dec 13 2026)

Plan filed first: `lab59_plan_playoff_divisions.txt` (8:02am Central, commit 279b4e3). A 7:55am outline went to
Gemini; its review was folded in before filing.

**What it does:**
- **Part A:** grades the League tab's playoff odds on every finished season of the built-in leagues' chains. It runs
  the page's own code (`../playoff_odds/po_core.mjs`) with the page's division rules, the same Win Now value for
  every team, and 3,000 seeded seasons, as of Week 3 through the second-to-last regular-season week. It's compared
  with a records-only baseline on the same draws.
- **Part B:** checks Sleeper's documented default division rule against real brackets.

**Runs in GitHub Actions** (Sleeper's API): Actions → "Backtest playoff odds" → Run workflow → lab59 (the default).
The log prints pooled numbers only, and nothing is committed. In order, it prints:
1. step 0 (b) and (c);
2. the parity check against Dec 10's +15.0%, which is read first;
3. the groups (division rules / no divisions / divisions without a custom rule / rule mismatch / all);
4. Part B.

**Files:**
- `l59.mjs`: the runner. `node scripts/backtests/lab59/l59.mjs LEAGUE_ID ...`; the workflow passes the
  DEFAULT_LEAGUES ids. `--selftest` runs it on made-up seasons from tests/site/fixture.mjs.
- `l59_selftest_out.txt`: the self-test printout. It's an end-to-end check of the code, not evidence: the made-up
  brackets are built from the same seeding logic, so step 0 (b) and Part B must pass on them.
  - With `L59_BREAK=1`, one made-up bracket gets a team that missed the playoffs. Step 0 (b) then reports 0 of 1, and
    the season moves to "rule mismatch", so the check isn't blind.
- Step 0 (a) is `../playoff_odds/po_core_step0_out.txt`: po_core matches the page exactly, re-run on this commit.

**Result:** not run yet. It needs the workflow run after these files are pushed.
