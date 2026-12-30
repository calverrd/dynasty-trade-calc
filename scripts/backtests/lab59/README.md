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
  owner's league ids (the secret MY_LEAGUES; scripts/my_leagues.mjs). `--selftest` runs it on made-up seasons from tests/site/fixture.mjs.
- `l59_selftest_out.txt`: the self-test printout. It's an end-to-end check of the code, not evidence: the made-up
  brackets are built from the same seeding logic, so step 0 (b) and Part B must pass on them.
  - With `L59_BREAK=1`, one made-up bracket gets a team that missed the playoffs. Step 0 (b) then reports 0 of 1, and
    the season moves to "rule mismatch", so the check isn't blind.
- Step 0 (a) is `../playoff_odds/po_core_step0_out.txt`: po_core matches the page exactly, re-run on this commit.

## Result (GitHub Actions run #3, Dec 13 2026, commit 654f4ce; `l59_out.txt`)

Read in the order the plan set:

1. **Parity first.** The 6 seasons without divisions from 2023-2025 give a pooled playoff skill of +15.4%, against
   Dec 10's +15.0%. That's within the 0.5-point tolerance, so this code reproduces the Dec 10 port where they should
   agree.
2. **Step 0 (b).** The custom division rules reproduce Sleeper's actual playoff field in only 2 of 4 division seasons:
   bye teams 4 of 4, round-1 pairings 2 of 4. The other two are graded apart as "rule mismatch".
   - The team-week counts suggest the two matching seasons are one of each custom-rule league, and the two mismatches
     are one league's two earlier seasons.
   - That fits the league's rules having changed, or a manual seeding, but the pooled log can't confirm it.
3. **Division-rule seasons (2):**
   - playoffs: −1.7% equal-season skill (−0.0% pooled), better than records alone in 1 of 2;
   - title: −13.0%;
   - by games left: better with 1-7 games left, worse with 8-11.
4. **Rule-mismatch seasons (2):** playoffs +1.2%, better in 2 of 2.
5. **No divisions (6):**
   - playoffs +15.4%, better in 5 of 6;
   - bye +6.9%;
   - title −0.9%.
6. **All 10:**
   - playoffs +8.5% equal-season (+6.9% pooled, against Dec 10's +5.6% pooled);
   - bye +6.9%;
   - title −1.1% equal-season (+0.4% pooled).
7. **Raw-PPG fallback** (printed only: no pull toward the league mean): division seasons −11.1%, all +2.3%. Pulling
   teams toward the mean matters, especially in division leagues.
8. **Part B:** no reachable season has divisions without a custom rule. Sleeper's default rule can't be checked on
   real brackets here, so per the plan it would ship only as a correctness fix.

**Read-out (the plan's rule):** in the seasons where the page's division rules match Sleeper, the model still doesn't
beat records alone (−1.7%). So J8's gap isn't explained by the Dec 10 port, and division-specific model work needs its
own plan. With 2 seasons per group, −1.7% and +1.2% can't be told apart from each other or from zero.

**Owner, Dec 13 (after the run):** the league didn't change its seeding rule, but it ran its first season
differently, to sort teams into the stronger and weaker divisions. That accounts for one of the two mismatched
seasons. The other is unexplained. The candidates are Sleeper's division numbering differing that season, a
tiebreak, or a manual seeding. A private per-league check in the owner's browser is the next step, then a follow-up
plan that leaves out the first season of a league whose first season ran differently. That rule is written down here
before the rerun.

**Private per-league check (Dec 13, the owner's browser; details stayed in the chat).** For the quota league, the
playoff field in Sleeper's actual bracket each season:
- **2023 (its first season, no earlier season):** the top 8 records overall, 4 from each division.
- **2024:** all 8 from division 2. The divisions had different names then.
- **2025:** 6 from division 2 + 2 from division 1, so the current rule matches.
- **2026 (in progress; bracket already set):** the top 8 records overall, 5 + 3. That's not the current rule.

So the two mismatches are rule history, not a model or code error. 2023 is the first season the owner flagged, and
2024 used an 8-from-one-division field.

**Owner's decision (Dec 13):** model the playoffs on 2025's rule (6 + 2). That's the league's rule, so the page keeps
it, and Sleeper's 2026 bracket (the top 8 overall) isn't treated as the rule. The "division rules" group above is
already the 2025 seasons, so the result stands as read, and there's no rerun with older rules.

## Where I'd look hardest

1. **Two seasons per division group.** Nothing about division leagues is settled by this run. The public log is
   pooled, so a per-league look needs a private run: the owner's browser, as Dec 10 did, with nothing stored.
2. **The rule-mismatch seasons.** Their real seeding rule is unknown, so they were graded under the current rule,
   which can only handicap the model.
3. **No Win Now.** The live page spreads teams by lineup value early in the season, and this grade can't see that part.
4. **The parity check covers only the no-division seasons.** In those, the page's code and the Dec 10 port should
   agree, and they do (+15.4% vs +15.0%). It says nothing about the division logic beyond step 0 (b).
