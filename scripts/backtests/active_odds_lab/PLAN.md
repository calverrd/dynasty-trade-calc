# Game-day active odds for injured players (plan filed Dec 20 2026; runs in January after Week 18)

**Owner, Dec 20:** "build it and have it ready to go for january." The idea came from a public injury-report model.
We rebuild it from nflverse files ourselves and don't copy its code.

**Why.** Today the weekly model knows only a yes/no Questionable tag (build_proj.py, `questionable`). A player still
Questionable at run time keeps his whole projection. Patch 106's late-news rule zeroes him only when Sleeper has
already ruled him out. A Questionable player who missed every practice sits far more often than one who practiced in
full. The page treats both the same.

**Found while building (Dec 20):** the weekly lab frame (`pl_base.py` D) has no rows for weeks a player didn't play.
In 2025, none of the 101 Questionable players who were inactive are in it. A test on the frame alone would only ever
see the Questionable players who played, so Stage B adds those weeks back (below).

## Data (prep_inputs.py)
- nflverse `injuries_{y}.csv` (final report status, the week's practice status, primary injury) and
  `roster_weekly_{y}.csv` (game-day status), 2019 on. 2019 is the first season with game-day INA statuses (data limit,
  CLAUDE.md rule 5).
- Kept: QB / RB / WR / TE regular-season rows.
- Label: active on game day, meaning the roster status is ACT (1) or INA / RES (0). Other statuses are dropped and
  counted.
- Role comes from the weekly frame: snap share (recency-weighted, `snap_ew`) at his last played game before that week.
  A player with no earlier game that season or the season before gets the median, plus a missing flag.

## Stage A: the odds model (run_active_odds.py)
- Logistic regression on every injury-report entry. Walk-forward: season S is trained on 2019..S−1 and scored
  2020..2026, seven seasons. 2026 joins once Week 18 is final.
- **Baseline:** final report status alone (Questionable / Doubtful / Out / none), as rates from the training seasons.
- **Variants (k = 3):**
  - a) status × practice status (DNP / LP / FP / none), plus position;
  - b) a + role (snap share) + games missed earlier this season (0, 1, 2, 3+) + body part (12 groups);
  - c) b + the player's own history: his shrunk average of (active − predicted) on earlier report entries, built
    out of fold inside training. The shrink is n0 = 10, hand-set with no source and checked only at this one value.
- **Primary population:** Questionable on the final report, the rows the page gets wrong today. Also printed: all rows
  and Doubtful.
- **Metrics:** log loss (primary) and Brier. Calibration by tenth (shown vs active rate). Week-block bootstrap, 3,000
  draws, 90%, Bonferroni k = 3.
- **Pass:** Questionable log loss range below 0 vs the baseline, better in at least 5 of 7 seasons, and the largest
  calibration miss in any tenth with 50+ rows within ±0.08. If more than one passes, the simplest wins (a, b, c).

## Stage B: what it does to the weekly projections (run_proj_effect.py)
- **Rows:** every Questionable player-week on the final report, 2020–2026, played or not.
- **Projection:**
  - Weeks he played: the weekly model's walk-forward projection from the lab recipe (`pl_base.py` base run). It is
    in-sample for the seasons it trains on, so only seasons after each fit are used.
  - Weeks he sat: there is no frame row, so the stand-in is his most recent walk-forward projection before that week
    (that season, else none, and the row is dropped and counted). This stand-in is the weakest assumption in the lab.
    As a check, the result is also printed with each sat week's stand-in replaced by his projection for his next game.
- **Actual:** his PPR if active, 0 if inactive.
- **Variant:** projection × P(active) from Stage A's winner. Today's page is the baseline.
- **Metrics:**
  - MAE and bias on these rows;
  - start/sit: pairs in the same position and week, between a Questionable player and anyone else, both inside the
    position's start/sit tier (QB 6–16, RB / WR 12–36, TE 6–16, by the base projection), correctly ordered;
  - the same at the page level, through the blend: page = Sleeper + w × (ours − Sleeper). This uses 2022–2025 rows with
    Sleeper, and Sleeper's projection for a sat week is carried forward the same way.
- **Pass:** MAE range below 0 (k = 1) and better in at least 5 of 7 seasons; start/sit not worse by more than 0.5 point.
  The page-level result is reported but doesn't gate, because Sleeper rows exist only for 2022–2025.

## What a pass would change (not before the owner says so)
- **Projections page:** a Questionable player's projection becomes projection × P(active). He'd get a "plays X%" tag,
  and his "if he plays" number stays in the drawer. Whether the page shows the expected number or the if-he-plays
  number is the owner's call.
- **Streamers:** the "If he sits" rows could use P(active).
- **Process:** NUMBERS.md rows for every hand-set number above, in the same commit.

## Self-tests (rule 4)
- The label join drops no injury row silently: counts are printed by roster status.
- Non-degenerate: each variant's predictions differ from the baseline's on at least 5% of Questionable rows by 0.02+.
- Failure injection: a planted row with a missing practice status and an unknown body part gets odds, not an error.
  A week whose roster file is missing is skipped and named, not scored as all-inactive.
- Walk-forward: no row of season S is in its own training set (asserted).

## Where I'd look hardest for my own error
- **The sat-week projection stand-in (Stage B).** It decides how much a wrong 100% costs.
- **RES (placed on IR the same week) counts as inactive.** Patch 106 already catches some of these through Sleeper
  late news, so Stage B prints the result with and without the players that rule would have caught. This only works
  for weeks with a Sleeper status in the projection logs, which is 2026 only; earlier seasons can't be split.
- **Practice status is the week's last listed one** (nflverse keeps only that). A Wednesday DNP that turns into a
  Friday full practice reads as full.
- **Role from the frame is missing for players with no recent game.** Those get the median and a flag, so rookies and
  returning players are the weakest rows.

## Amendments (Dec 20, after Fable's design review; before any real run; these supersede the matching lines above)
- **Stage A:**
  - **Label check first.** Out rows must be active less than 1% of the time (printed). Also report a "played a snap"
    label (snap counts from 2012) as a check that could let training start in 2016, when Probable was dropped.
  - **Fit on Questionable rows only,** so the role and body-part weights aren't diluted by Out rows. Doubtful is
    reported from its own fit.
  - **Comparisons:** variant a against status-only, then b against a (k = 2), each by the same rule. "Simplest wins"
    meant b could never win.
  - **The player-history term (c) is dropped.** Training rows' history includes their own outcome and scored rows'
    doesn't, so its weight comes out too large.
  - **Calibration by status × practice cell,** not tenths (variant a has about 16 distinct values). Gate: the
    Questionable–DNP cell within ±0.05 with 200+ rows (hand-set, no source; Fable's suggestion). Other cells are
    reported.
  - **Live use** applies the odds only after Friday's final report, the report the model learns from.
- **Stage B:**
  - **Sat weeks** get a placeholder row for the scheduled game, inserted before the lag features are built. The model
    then projects him exactly as it would have that week. This replaces both the carry-forward stand-in and the
    next-projection check. It needs the frame builder (`pl_base.py` D) to take the placeholder rows; that is built
    and checked before January, with no outcomes used.
  - **The expected number** (projection × P(active)) is graded on squared error and bias, not MAE. MAE rewards
    shading a likely player down, and below 50% it prefers 0.
  - **"If he plays"** is graded on MAE over played weeks.
  - **Start/sit** is scored in points: the actual points of whichever player each method starts, summed over the same
    pairs. Not worse than today by more than 0.25 points per decision (hand-set, no source).
  - **Report only:** actual minus projection for Questionable players who played, by practice status.
  - **Pass:** squared error range below 0, 5 of 7 seasons, and the start/sit rule.
- **Page, if it passes (owner's call):** show "if he plays" plus "plays N%", and order by the product.
- **Daily practice archive:** start now. nflverse keeps only the latest practice status, so a daily snapshot of the
  injury file's current week can't be backfilled later. That is a workflow on main (data only, no model change).
- **Label (Dec 20, second amendment, before any real run):** "active" is now **played an offensive snap** (nflverse
  snap counts via the DynastyProcess id file, as the live build joins them). The weekly roster's ACT was wrong for 77
  of the 79 Out players it marked active, and 664 report rows were ACT with no snap; snap counts agree with INA / RES
  every time.
  - The Out label check is now 0.08%.
  - Sat weeks for Stage B are Questionable rows with no offensive snap: 1,243, at most 14 per player, so 14 placeholder
    passes.
  - Stage B is rewritten for the placeholder rows: build_frame_ph.py builds them, check_frame_ph.py checks them.
- **Placeholder rows built and checked (Dec 20; outcomes of the sat weeks unused):**
  - Of 1,243 no-snap Questionable weeks, 68 have a stat row in the build (a special-teams stat or a snap-count gap), so
    they keep their real frame row; 20 fall on the build's upcoming week. That leaves 1,155 placeholders in 12 passes.
  - Every placeholder's ppr_l4 / ppr_std / last_ppr matches a hand rebuild from the build's own history (3,465 of
    3,465; `out/check_frame_ph.txt`), and none carries its own week's stats.
  - Stage B smoke (2024, P(active) shuffled) ran end to end.
  - Of 273 Questionable players with a snap, 144 have a frame row; the rest played snaps with no stat line and have no
    projection, so they're dropped and counted.
  - **Peek on record:** the smoke printed one real report line for 2024, Questionable players who played vs their
    projection by practice status (DNP −3.16, n 17). It is a report line, not a gate.

## Amendment 3 (Dec 28 2026, filed before the first real run): Stage A runs now, on 2020-2025 and 2026 Weeks 1-15

**Owner, Dec 28,** after the triage of the January weekly list (JANUARY_PROCESS.md section 14): "I would do the things that are worth it. I'm in the playoffs and can use
the projections. Particularly if they are more accurate than what sleeper is saying." This lab is on that list. No real run exists yet: the Dec 20 runs shuffled the
labels or the odds, and the one real line printed then is on record above.

**What changes: when it runs, and the last three weeks of 2026.**
- Stage A runs now, not after Week 18. Trained from 2019 (the data limit above), scored on 2020-2025 and on **2026 Weeks 1-15**: seven seasons, the seventh three
  weeks short. The pass rule is unchanged (range below 0 against its reference, better in 5 of 7 seasons, the Questionable-DNP cell within 0.05 with 200+ rows; k = 2).
- **2026 Weeks 16-18 are cut out of the three input files** (injury rows, roster rows, snap rows) after the download and before the script reads anything. They are
  the fresh check: once Week 18 is final, the winner as fit on 2019-2025 and 2026 Weeks 1-15 is scored on them once. That check is report only (three weeks is about
  150 Questionable rows, too few to gate).
- **The role input comes from `xframe.pkl`** (stack_lab/xframe.py: the builder's own `snap_ew` on every game with a stat line or an offensive snap, 2013 to 2026
  Week 15), not from `pl_base.py`'s D, which is not built on this machine. It is the same input, as the live build makes it, read the same way: his last row before
  that week. Variant a does not use it.
- **One report line is added before the run:** Questionable rows by part of the season (Weeks 1-6, 7-12, 13-18), shown against actual, for each variant. The use the
  owner has in mind is Weeks 17-18, where teams rest players and shut them down; the test's 2026 stops at Week 15, so 2020-2025's late weeks are the only evidence
  for that stretch. Report only; no gate, no choice made from it.

**What does not change.** The variants (a, then b against a), the label (played an offensive snap), the fit on Questionable rows only, the self-tests.

**Stage B does not run under this amendment.** It was written on Dec 20 against the fixed blend. The page has shown a learned mix since Dec 22, and since Dec 24 that
mix reads which teammates are out or back. Stage B has to be pointed at the number the page shows now, in an amendment of its own, before it runs.

**What a pass gives now.** A table for the owner: how often a Questionable player has played, by his last practice status. Nothing on the site changes. The plan's
caveat stands: the odds describe the Friday report, so they apply after it is out.

**Where I'd look hardest for my own error:** (1) the cut of Weeks 16-18 is by hand on three files; the script prints the last 2026 week it sees, and the run stops if
it is past 15. (2) nflverse keeps only the week's last practice status, so "limited" may hide a Wednesday miss. (3) The label needs the id file's link from a snap-count
id to a player id; a player without one reads as inactive. The Out check (under 1% active) guards the other direction only, so the share of Questionable rows with no
id link is printed.

**First run under Amendment 3, Dec 28: stopped before any score, a code fault.** The join of the role input failed on the id column's type (the csv reads ids as
strings, the frame holds objects). Seen before it stopped: the row counts (13,321 report rows, 2019 to 2026 Week 15), 0.3% of 3,253 Questionable rows with no id
link, the Out check (0.08%), 594 roster-active rows with no snap. No odds, no score. Fixed by giving both columns one type; nothing else changed.

**Second run, Dec 28: Stage A scored (out/active_odds_out.txt).** Both variants pass; the write-up is in README.md. After the scores were read, one report line was
added and the script rerun (same scores): the same scored rows by his role (recent snap share 60%+, 30-60%, under 30%) and last practice status. It is a breakdown,
not a fit; nothing was chosen from it.

**Looked at for Stage B, Dec 28 (counts only, no error scored): Sleeper's archive can't grade it.** Of the Questionable player-weeks in the test who did not play,
5% to 12% a season have a Sleeper projection in the archive; of those who played, 93% to 99%. Sleeper drops the number of a player who ends up sitting. So the
archive holds no "what the page would have shown" for the weeks that matter most to Stage B, and a carried-forward stand-in is the weak assumption this plan already
names. The site's own run logs do keep Sleeper's number before kickoff (data/projlog), but only for late 2026. **Stage B as "the shown number x the odds" therefore
waits for a season of logs (2027).** What Stage A alone supports is a "plays N%" note beside a Questionable player, with his number left as it is: the owner's call.

**From the checker's second pass on the consensus work (Opus 5.6, Dec 28; it read the lab before Amendment 3 was filed, and its report came back after Stage A had run).**
- *No week cutoff in either scoring script.* True of the scripts as they stood. Amendment 3 cut Weeks 16-18 out of the input files and made `run_active_odds.py` stop
  if a 2026 row past Week 15 is in them. `run_proj_effect.py` (Stage B) still has no cutoff and must get one before it is ever run.
- *Stage B compares against our raw model's number, not the number the page shows.* Agreed; it is why Stage B did not run (Amendment 3).
- *"5 of 7 seasons" with a part-season 2026.* Amendment 3 says the seventh season is three weeks short and keeps the rule.
- *A review of the plan before the first run.* **Not done for Amendment 3.** The plan had Fable's two reviews on Dec 20; the amendment that moved the run to now
  was filed and run the same hour with no checker reading it first. The result stands as scored, and it is marked as not yet seen by a checker.
- *The year of the look.* Scored on Dec 28, so Stage A is a 2026 look and outside 2027's eight (REGISTER).

