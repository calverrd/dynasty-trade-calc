# January decision process (filed Dec 20 2026, after Fable's second design review; before any January run)

How every January challenger is judged and in what order. It replaces the "Go" checklist's bar where the two differ:
CLAUDE.md's checklist still says *when* to run (after Week 18, on swarm/dec-updates); this file says *how* to decide.
RED_TEAM_CHECKLIST.md lists the runnable checks each prospect lab prints.

> **Struck, Dec 30 2026.** The owner: "Yes. Drop January work on the old models. Everything will be switched over to 2.0". Whatever sections 1 to 6, 10, 13 and 16 say about improving the **old** prospect and rookie models no longer runs: the Years 1-3 label switch
> and `labels.py`, P-04, R30's tiers, R64, the cap for backs, the WR EPA challenger, challenger M and its gate, the shared Year 2-3 update, and the Hold test on M's odds. What they say about how to judge a test (the bar, one look, the order, the checks) still holds, and so does everything
> about 2.0, the weekly numbers, the trade pages and the lists. JANUARY_PLAN.md (branch `january-merge`) has the list row by row, and what 2.0 has nothing for.

## 1. The page's label (decided)
- **Hit** = a season at the mark in **Years 1–3**, 8+ games: WR 14+, RB 15+, TE 12+ at +0.5 per catch, QB 20+ with
  6-point passing TDs. **Starter** = the second mark, same window. The owner decided this Dec 20; it replaces "a
  season ever" for WR / RB / TE.
- **One label function, built before January** (`scripts/predraft/labels.py`, not wired live until the refit). Every
  builder uses it, so the five implementations agree on:
  - **what a game is (owner, Dec 21):** WR / RB / TE = 1+ offensive snap, with or without a stat line (0 points); QB = a pass attempt or a run (whether to
    ask for a minimum number of attempts is still open, next line but one). The 2011 season has no snap counts, so it keeps stat-line games. It holds for the
    hit labels and for every per-game input: rookie PPG, games played, share of games. Counted (jan_prework/games_rule_count.py), classes 2011–2023: hits at
    the headline mark don't change at WR or RB; TE loses one (Hunter Henry's 2017, 12.45 → 10.67). The inputs move more: 273 of 574 rookie seasons since
    2013 gain at least one game. Starts with the refit; the site doesn't change before it;
  - the game gate (8+ games everywhere; today best-two uses 7+ in weeks 1–17 and the hit uses 8+ in all weeks);
  - the week range (every regular-season week, so post-2021 Week 18 counts the same way the whole season did before);
  - QB games (a game counts with a pass-attempt minimum, so a relief appearance doesn't dilute PPG; the flips are
    printed);
  - TE +0.5 by the **modeled** position;
  - nflverse as the only outcome source (P-04's rule). The sheet's career columns get labeled as such on the page.
- **"Is the season final?"** One function, driven by the stats file's final-week flag, replaces the month test copied
  into `build.py`, `wr_model.py`, `rbte_model.py` and `qb_model.py`.
- **The WR EPA challenger** keeps its frozen primary (best-two RPS, JANUARY_SPEC.md) and must also be **not worse on
  the page's label**.

## 2. The bar
- **The incumbent, not pick-only.** A challenger passes only if it beats **today's model** with the range below 0
  (Bonferroni within its lab) and wins most classes or seasons. Today's models already beat pick-only, so "beat
  pick-only" would pass a challenger worse than what's live.
- **Dropped gates:** "calibration slope covers 1.0" (it almost always passes at these sizes), "point estimates
  decide", and a family-wide Bonferroni (it leaves no power on 27–57 hits).
- **Bias gate in every weekly lab** (J7 included). MAE rewards projecting low: in the betting-line test the version
  that lowered totals gained 0.027 MAE while bias went −0.16 → −0.23. Every weekly result prints bias and squared
  error, and a challenger may not move bias away from 0 by more than 0.05 PPR (hand-set, no source).
- **Removal rule (filed now):** each adopted input is re-scored on every newly settled class (prospects) or finished
  season (weekly). It is removed if two in a row go against it. Expected false passes across five labs at 5% each:
  about 0.25.
- **One register per dataset:** `scripts/backtests/REGISTER.md` lists every variant ever scored on each sample
  (prospect classes 2011–2023; weekly 2013–2026), with its date and lab. The search-replay shuffle (JANUARY_SPEC step
  4) replays the prospect register.

| Challenger | Kind | Primary metric | What the 2026 season can do |
|---|---|---|---|
| Years 1–3 label switch | definition | none; consistency checks, P-04's stop rule | settle the 2024 class |
| R30 tiers, N85 BUY gate, J20 | definition / descriptive | none; consistency checks | nothing |
| WR EPA (frozen) | new information | best-two RPS + not worse on the page's label | veto only |
| ~~TE variants~~ | **waits for 2028** (Dec 21 budget order; HaSS and weight are a stopped line, yard share is below the cap) | — | — |
| ~~RB ridge vs L2 logistic~~ | **waits for 2028** (Dec 21 budget order; when it runs: keep the ridge unless the range clears 0) | — | — |
| WR garbage-free target shares | new information | MAE + bias gate + squared error | **the owner's call** (section 14): filed as "decide, because it is frozen now", but 2026's played weeks were in its first scoring (2022–2026), so only the weeks after that are unseen |
| ESPN in the WR / TE blend (QB dropped, REGISTER Dec 20) | new information | MAE + bias gate + squared error | decide (the pregame-snapshot check passed Dec 22, narrowly and on one week; see §3's J24 note) |
| Game-day active odds | new information | log loss (A), then squared error and bias (B) | decide, as one of seven first-look seasons |

## 3. Order
**Fable reviews the January work (owner, Dec 20: "when we work through our january list, remind me to have fable look
it over").** Claude reminds the owner and builds a Fable bundle at each checkpoint below. A step's results don't count
as final, and nothing goes to main, until Fable's review of that step is back and worked through:
- **before the first run:** the plans and filed rules for every lab;
- **after step 2:** the label switch's baseline;
- **after steps 3–4:** the challenger results and the refit;
- **after step 5:** the weekly results.

Gemini's confirmation pass still follows for any page change.

**One chain (Dec 21, Fable review 9).** Some steps need another's result, so they run in this order:
1. label switch;
2. challengers;
3. refit;
4. Year 2–3 challenger M: its gate, then the 2024 tripwire (it took the TE lab's place Dec 21; that lab's two looks were scored early and failed);
   then the shared Year 2–3 update, if its plan is filed by then (y2_shared/PLAN.md, a draft from Fable's Dec 24 review): it reads the odds M's gate settles;
5. the Hold rookie-odds test.

- **What depends on what:**
  - M's gate needs the refit's odds.
  - The Hold test needs M's decision.
- **`HH_FIT`** (the Hold card's odds) is refit after each step that moves the Year 2–3 or prospect odds.
- **Year 2–3 challenger M** (Dec 21, Fable review 11): after the refit and before the 2024 class joins any training, y2_unified/FREEZE.md's gate, then its tripwire.
- **Before step 4,** the Year 2–3 scripts move onto `labels.py`, so parity is checked against the new label.
- Weekly and K / D/ST work (step 5 below) doesn't depend on this chain and can run alongside it.

1. **Input fixes on the old labels,** each reported alone (P-04 says this). The RB 15+ ≤ 12+ cap goes in here: no row
   in today's files breaks it, but an edited pick on the page could.
2. **The label switch** with the same model forms. That becomes the new baseline; it is a new target, so P-04's stop
   rule is the check.
3. **Every prospect challenger against that baseline.**
   - Same-position winners are then fit **together**, and the combination is checked.
   - WR EPA is judged against both bases, with and without the breakout form (F2, a February item), because the notes
     say the breakout cutoff trails the model without it walk-forward.
   - **J24 note, ESPN's pregame check (Dec 22; nearmiss_lab/j24_step0.py, out/j24_step0.txt).** Saturday night's snapshot against a fetch after Monday's game, Week 15 of 2026.
     Filed rule: within 0.1 for 95%+ of players. **Pass, 95.5% (567 of 594).** Of the 342 projected above 0 it is 92.1%, so it rests on counting everyone, as filed. The 27 that
     changed look like news before kickoff (six to 0, teammates up). Players projected both times who played got no closer to the actual score (MAE 4.122 to 4.158), and
     nothing that had kicked off before the snapshot moved (125 rows of Week 15, all of Weeks 13 and 14). No sign of a rewrite after games. One week only.
     ESPN's kept number is its last one before kickoff; the site builds earlier, so a live blend has to be graded on what ESPN showed at build time.
4. **One refit with the winners, then the tier cuts once.**
   - Each tier needs 15+ settled players, and adjacent tiers must be separated, else they merge. Hits fall about 16%
     on the new label, so the 70+ tier shrinks.
   - Then everything that reads the odds (list below).
5. **Weekly challengers:** step 0 and the snap-rows look first (scripts/backtests/snap_rows/PLAN.md, Dec 21): the current model re-scored on every
   offensive-snap game, then the one look that changes what the model trains on. Then ESPN, then active odds, all on that grading set.
   - **If `models-dec22` is on main by then, the baseline is the learned mix, not the fixed blend** (stack_lab grades on the same offensive-snap set). The mix already takes back most of what the snap-rows look was after:
     with it on top, training on no-stat games was worth −0.013 squared error on 2018–2021 (dev5.py). An outside review (Dec 22) puts that look's chance of passing at about 25%, from 60%. Its plan needs a revision
     filed before it runs: which number is "today's", and condition 6's "today's weights".
   - The **double-discount check**: do Sleeper's or ESPN's projections already lower Questionable players? Measured on
     2022–2025 rows before Stage B runs. If they do, the page's multiply is applied to our number only, before the
     blend.

## 4. Everything that reads the prospect odds (all updated in the refit commit)
- `data/predraft-{wr,rb,te,qb}.json` and `data/predraft-b2s.json` (projected best-two PPG).
- **The Year 2–3 model,** which takes pre-draft odds as an input. Its training classes' odds were fit with the
  held-out class's outcomes (small effect; rechecked after the refit).
- **The BUY gate (N85)** and its record.
- **Pages:** Prospects (tiers, Result legend, tier track records), Profile Buckets, the Draft Board, the Rookies tab's
  pre-draft tier, the player card, the strategy tags.
- **Docs:** the pinned scorecard (NOTES §6a) and "How it works".
- **The Hold card** (trade calculator): its Hit read sums the Year 2–3 odds, so the refit moves it. Rerun
  hold_read/hold_hit_fit.py on the refit odds in the same commit.

## 5. Systematic checks (report in January; act on what they find)
- **The age rule for the upcoming class:**
  - ages are estimated from the first season with stats, so a redshirt reads a year young;
  - replay the rule on settled classes and count the early-breakout / early-declare flips;
  - needed before April.
  - **The recruit year is still wanted here (Fable, Dec 26):** the recruiting *rating* is dropped, but `cfb_recruits` also gives a true first college fall. It reads no outcomes, so it isn't a look. Known first: 77 of 865 matched players have two or more recruits of that name in the window, and the
    shadow run takes the highest rated, the wrong tie-break for a year; the file starts in 2008, so 79% of the 2011 class and 43% of 2012 don't match; and the 2026 class matches 53–71% by position.
- **WR rank-in-class:** every class gets the same odds ladder, so a WR1 at pick 4 equals one at pick 20. Check class
  totals against the count of early-round WRs.
- **Rounds 1–3:** the build report's AUCs there are 0.65–0.74, against 0.86–0.91 pooled. Every prospect lab reports
  inside Rounds 1–3.
- **The RB no-forty input:** rerun its random-flag test shuffled within round, and test Round 4+ in place of pick 105.
- **Tier rates:** show the model's average odds for the tier beside "x of n" (9 of 15 is a 39–78% range).
- **Choices that saw every class:** 258 lb, the 22% cap, age 20, pick 105 and the kept inputs. So "every rate is
  out-of-sample" overstates it, most at TE; the page's wording says so.
- **`build.py`'s validation section** describes a v1 model and fills before the folds. It is dropped, not fixed.

## 6. Trade calculator and Year 2–3 items (Fable's fourth review, Dec 20)
Done Dec 20 on main (b18233a, awaiting Gemini): the Hold odds became one fit on the leave-season-out curve, with wording
that names its support, and the 12-team pick fallback's year discount rolls with the season.

Before January:
- **calibrateAdj on trade-date values:** grade each logged trade on the values on its date (`histVal`), not today's.
- **"Add X" regraded:** rerun the suggested add through evalIds and print how often it flips the call as promised.
- **TE multiplier:** check the order it is applied in against the tiers it feeds.
- **Year 2–3 scripts:** the time weight is `t = k/tl`; move the scripts onto labels.py; print calibration for Round 4+.
- **The 2-year edge leans on Hold:** held-out weights 0.90 / 0.75, so it gets a range on the card, not a point.
- **Notes on record (no change):** Fair is a convention, not a fit. The Auto adjustment is fit to the market, so it
  isn't identified against outcomes. Undrafted rookies aren't in the Year 2–3 panel.

The nine ideas are pre-registered in scripts/backtests/REGISTER.md (Year 2–3 / Hold panel).

## 7. Weekly projections (Fable's fifth review, Dec 20)
Done Dec 20 on main (290e4f8, awaiting Gemini): the scorecard grades Sleeper's QBs at −2 per interception, the page
zeroes Doubtful, and each snapshot stamps its model.

Before January:
- **Bias-matched scoring replaces the 0.05 PPR bias gate.** Shift each challenger to the incumbent's mean by position
  before scoring, then compare. A pure 0.05 shift buys about 0.0075 MAE, more than several items that "passed".
  Re-score those items: P1 × 0.75, last-2, garbage-free shares, and the betting-line pair. (The owner's Dec 20 list of January's weekly work, further down, has neither P1 × 0.75 nor last-2; a Dec 21 note in jan_prework/PLAN.md re-scores them. The owner closed P1, R4 and R2 on Dec 28: section 14.)
- **Start/sit tiers ranked by the average of the sources compared,** not by one source (Sleeper from 2022, the base model
  before). Add points lost per wrong call on pairs within about 3 projected points. Print deeper tiers for the 24-team
  league.
- **Done Dec 22 (stack_lab): 80.5% of 1,033 saved numbers unchanged to 0.05, 7 moved 2+ points, so the archive is pregame.** Sleeper archive rewrite check: the Week 13–14 snapshots' sleeper_ppr against what the endpoint returns now,
  including the players missing from each. Every 2022–2025 comparison rests on it.
- **Ranges:** coverage by position × projection band and by season. Add a note that P20 = 0 can't be undershot. Ranges
  are fit on played weeks, so a Questionable player's floor is too high. build_ranges' QB centre also uses raw pts_ppr.
- **J7 judged on `tdgm`,** with the live weeks as a veto. "4 of 5 weeks" passes 19% of the time by chance, and `tdg`
  fails the bias gate.
- **Start/sit odds:** the 70% cap sits under the 75–82% observed at gaps of 5+, and the divisors were fit on ours, not
  the blend.
- **January graders on the −2 rule:** jan_grade/grade_props.py reads r[2] raw for QBs.
- **Scorecard design:** cumulative paired differences with week-block ranges; points projected for players who didn't
  play, by source; the first-snapshot grade beside the final one as the weekday headline.
- **xFP fallback:** log how often `xfp.fillna(ppr)` puts actual points in.
- **Blend wording:** name which QB weight produced the README's 4.65. Stop saying the QB weight was fit on 2025
  (0.6 was chosen on 2026).
- **Sample:** blend vs Sleeper is about 0.05 in the backtest, ±0.04 a week. Weeks 13–18 can only veto; 2027 decides.

Stopped (Fable):
- second-look rounds on the weekly data (about 30 variants in December);
- retesting P1–P3 (J16 closed for them);
- quoting 60.1% start/sit beside Sleeper's number;
- the "4 of 5 weeks" rule.

**A stamp on every verdict (from Dec 22):** a verdict's printout starts with the plan's hash, the commit it was frozen in and the time the run started (scripts/backtests/stamp.py on `models-dec22`), so a reader can check
the order without the commit times.

**Reopened Dec 22 by the owner** (branch `models-dec22`; REGISTER): Projections, Role Forecast, Schedule Edge and the kicker formula have new versions there. Once they're on main, January refits them with 2026 in (stack_lab/README.md has the
order), rebuilds the 2016–2025 stats files and finish-ranges.json, and drops J17, R33 and J6's re-weighting. NUMBERS R65–R67 are the open questions on them.
**From Gemini's pass on them (Dec 22):** `carry_over` (build_proj.py) can't tell that a player changed teams mid-week. **Fixed Dec 28, live the same day (be259bd)**: proj.json stores the team each number was made for. The first
description here was half right: a man who left a team still to play for one that had played wasn't carried, he was projected again for the old team, because the builder goes by his last game. Both are fixed; the wider fault is J68 (section 14).

**Last week's "Out" tags on Tuesday and Wednesday (found Dec 22, both sites, older than the weekly models).** `projOf` shows 0 for anyone Sleeper has as Out, Doubtful, IR, PUP or suspended, and most Out tags on a Tuesday are left over from the
game just played: 28 players on Dec 22, nine of them projected for 10+ points by Sleeper. The redraft Cheat Sheet has counted such a tag only from the Thursday after the team's last game since Dec 21 (`tagsFreshFrom`), so its number and the
Stats page's disagree until then.
- **Seen once, with no plan filed (rule 10):** the first Tuesday run of Weeks 14 and 15, players with 3+ points from Sleeper. 31 had such a tag and 22 of them played. Sleeper said 10.2 on average and they scored 5.7 (0 for those who sat). Squared
  error 82 showing 0, 45 showing Sleeper's number; average miss 5.65 and 5.94. So neither number is right, and a discount may beat both.
- **To test:** 0, the Thursday rule, and Sleeper's number × the share who play, on the Tuesday runs of Weeks 14-18 (data/projlog), with the share from 2011-2025 injury reports (was 2010-2025; the 2011 floor, section 13). Everything that reads the tag changes together: `projOf`,
  `weeklyInj` / `INJ_OUT_WK`, build_proj.py's `RULED_OUT`, and the redraft site's `vorp.js` and `stats.html`.
- **The dynasty Cheat Sheet (Dec 22) uses half until Wednesday evening** (NUMBERS N196; scripts/backtests/ros_tags/PLAN_2.md) and splits these players in two: DNP if he missed his last game, HURT if he played in it. In the
  same two Tuesday files, at any Sleeper number: 34 of 73 played (0–1 points 10 of 32, 1–3 points 5 of 14, 3+ 19 of 27) and scored 56% of what Sleeper had for them. Of 20 hurt in their last game (Tuesday depth charts, Weeks
  13–15) 5 played the next one: all 3 whom Sleeper had at 3+ points, none of the other 6 in Weeks 14–15. ros_tags/leftover_count.py counts it again on more weeks; try a share that rises with Sleeper's number.
- **The weeks after a tag, same sheet.** It uses counted return rates. For the window: a model of weeks to return in their place, with cutoffs after Weeks 15 and 16 too (the review's idea); suspended players on their
  own (they share the ruled-out line); players on IR whom Sleeper projects (4 of 5 with 1+ points played, Weeks 14–15); kickers (they borrow the other positions' rates); and a chance that falls with games
  ahead for players with no tag (they played 91% of their next games and 81% of the sixth after; the model has one number, 80% on average).

**Owner's call (Dec 20): drop the weekly second looks.** January's weekly work is:
- the Sleeper archive rewrite check (done Dec 22);
- re-scoring the weekly items that passed (WR / TE ESPN blends, WR garbage-free shares) under bias-matched scoring,
  with 2026 unseen (true for ESPN; the garbage-free shares had read 2026's played weeks);
- the Questionable active-odds lab.
- **J67 (Dec 25): `last_snap` in build_proj.py's inputs and the correction's,** in the refit with 2026 in. Passed on 2018-2025, 8 of 8 seasons (scripts/backtests/weekly_dec25). 2026 can veto it, once; Weeks 16-18 are the only fresh ones. Small: about -0.036 squared error on the number before the ranks. **On the page's number since Dec 28 it is about -0.012 and its range crosses 0; the owner keeps it on the list and it is checked again in January before it goes in (section 14).**

Non-weekly leads (young TE paid competition, contracts_lab) stay. See REGISTER.

## 8. Advice signals (Fable's sixth review, Dec 20)
Done Dec 20 on main (15e7b96, awaiting Gemini): the tag records count players once, say they're in-sample and name
their sources; csell_ir has no percentage; cbuy_top12 is too few to grade; rbuy_ir and rsell_gap are not shown to beat
a coin flip; the starter odds say "if he plays"; Streamers quotes 2026's 29%.

Before January (re-grades, no new looks):
- **Tag agreement today.** Take the share of players tagged on DynastyProcess / FantasyPros inputs that are also tagged
  on the page's KTC / FantasyCalc inputs. Under about 60% and the records don't describe the live tags.
- **A by-season table for every tag,** each player counted once, with the trim replayed inside each held-out season.
  This also settles where the young BUY's edge came from (2021–22 or 2023–24; nothing on record says).
- **Players counted once for csell_ir and rbuy_bucket.** The page shows snapshots for these two.
- **The R: record's off-list players:** how a player who drops off the value list is graded (backtest_market.py clips
  him to 1).
- **Log the tags and the report lists** (riser, hot, cold) in the signal log, or grade from the prediction log, which
  has them. Use one fixed setting (superflex, Blend), with a parity check against the page's JS. Logging is not a
  model change.
- **Forward record, January:** integrity only (J14). Sample needed to clear a coin flip: about 71 players for a true
  60% tag, 27 for 65%, 17 for 70%. The first real R: read is June 2027.
- **Streamers slot rates** recomputed with 2026 once it's final. Grading needs about 5 weeks for ±5 points overall and a
  season for slots or tiers, resampled by week. Beat-projection's base rate is 44% (bt_stream_out.txt), not 50%.
- **Starter odds bands:** WR 25–40% said 32, did 40; RB said 32, did 26.
- **Hot / cold, ± xFP:** hot adds about 6 points over unflagged high scorers; cold has no points signal. At 4 games,
  ± xFP past ±3 is about 36% chance alone. RBs over their xFP keep it up, so "over" at RB isn't a fade.
- **REGISTER:** count the tag looks (the first trim, gapvar, cuts).
- **rbuy_ir wording (Gemini nit, Dec 20):** "not shown to beat a coin flip" now sits before "so it's a short flip: sell
  once he's back". Smooth it when the tag rules are revisited after the overlap check.

- **Waiver order and "expect next" (Dec 21, scripts/backtests/waiver_report/FREEZE.md):** two fitted forecasts passed on 2016–2025. Refit on 2013–2025,
  check once on 2026, then build. Reported beside them: FantasyCalc's redraft order on the free agents in the prediction log.
- **Weekly Report lists (Dec 21, scripts/backtests/report_cuts/):** the cuts stay. Two calls for the owner: (a) movers picked by the forecast instead of the role-score change (about 60% of
  the list changes; its trade-value record isn't measured yet, and BUY is trade advice, so measure that first); (b) a BUY rule on price (cheap risers 82%, priced 57%, newest game fine) instead of
  "expect next" 8+. The price split was found on these seasons, so it needs one check on 2026 (a 2027 look). Running hot stays as it is: it is HOLD advice, and the forecast list holds value less often.
- **Injury fill-ins ranked by projection (Dec 21, scripts/backtests/scout_lists/):** built and tested on branch `scout-rank`, not live. Passed on Sleeper alone, just missed on the page's blend in deep pools. One check
  on 2026 with the logged free agents and the page's own projections, then ship or drop.
- **Early betting lines: closed (Dec 21).** The Odds API's free check (odds-check.yml, run Dec 21, 7:44 p.m. Central): only the coming week's games have lines (14 games, none for Weeks 17–18), and on one October Tuesday in each of
  2020–2025 it listed only that week's games. Its paid history ($30) would add nothing over nflverse's lines for the coming week, so it isn't worth buying for Schedule Edge.
- **Not going to January (Fable review 13, Dec 21):** schedule edge's spread (at 200,000 draws its low end is still +0.0001, so it counts as a miss) and D/ST from parts
  (3 more right calls per 1,000 pairs; 15 of 24 seasons against the live number).

Stopped (Fable):
- the J13 RB confirmation on 2026 (it can't decide anything);
- more cut searches on the tags;
- reading tiers or reasons off single Streamers weeks;
- CHEAP / PRICEY, including any graded shadow record.

## 9. League tab (Fable's seventh review, Dec 20)
Done Dec 20 on main (3bb4a05, awaiting Gemini):
- the no-Win-Now playoff odds shrink toward the league mean;
- po_core.mjs runs again, with new step-0 checks;
- the trend and divisions notes, and the Title note;
- no Title change on trades, and whole-point changes.

**Owner's call (Dec 20): teams out of the playoffs keep their Contender tag** (and its C: tags). No change.

Before January (no new looks):
- **J8 grade:** po_core as of each week with all-0 or all-equal Win Now (since Dec 20 the same thing: the league-mean
  shrink), divisions and brackets applied. Report division seasons separately; resample by league-season. This grades
  everything but the Win Now term.
- **Weekly odds log** from now on, with no league or team names, so the Win Now term can be graded forward.
- **By league format:** spread, mean and between-team spread. The weight of 8 implies teams differ by about 7.8 points
  (22 ÷ √8), which the seasons can check.
- **Pre-game win chances** graded on 2026's archived projections and Sleeper's saved starters. The 960-game check
  graded the season-mean version, not the projection version.
- **1.01 odds as-of:** they can't be graded yet; as-of mode divides today's Max PF by the earlier week count.
- **Team types:** they're conventions that survived Lab 61, which tested stability, not usefulness. Describe them that
  way.

Stopped (Fable):
- describing the team-type cuts as validated;
- more cut searches on 156 team-seasons;
- tuning the slope clamp on one league;
- reading title-odds differences on 10 champions.

## 10. WR early declare by era (Dec 20; outside models, then the owner's reviewer)
An outside model's early-declare flag broke on 2020–23. In ours it weakened: given pick, +1.33 log-odds (2011–19) to
+0.61 (2020–23). That change is about one standard error, so it isn't distinguishable from chance (raw effect 1.39 → 0.87,
change 0.52, SE 0.72). Lab B's era calibration for the whole WR model was +0.1 (2011–16) and −0.2 (2017–23). The Dec 20
table used `up` (best season ever, career to date); January redoes it on the Years 1–3 label, where 2020–23 are finished.
- **Rule, filed before the run:** the shipped early-declare term is checked on held-out 2020–23 classes (held-out
  calibration of the term, Years 1–3 label). With about 20 hits in four classes the check will almost surely be
  inconclusive, and **inconclusive means the term stays as it is**. The term changes only if its 2020–23 held-out effect
  is below zero with its 90% range excluding the 2011–19 effect.
- **Free only if nothing changes:** checking the shipped term costs no look. Dropping it or adding an era term is a new
  variant and costs one (REGISTER).
- **Why it may last:** NIL money and the transfer portal keep good receivers in school longer, not only the COVID year;
  and "3 or fewer college seasons" depends on how a 2020 season is counted. Check how build.py counts it.


## 11. Pick-odds table (Fable's review 8, Dec 21)
- **The build writes which rows it pooled, and its counts.** `scripts/build_pick_odds.py` pools Hit and Starter-or-better
  separately. Today the page infers pooling by comparing each shown row with its raw audit group (main 0123b4a,
  check_pick_pooled G). The rebuild adds, for each row:
  - the pooled group for each measure;
  - the raw hit and starter counts, not only rounded percents.
  The page then reads them directly, and a hit-only pool gets its own tag. It's a data rebuild, so it waits for
  January.
- No odds change from this. It's display and audit fields only.
- **The 2028 prospect lab (scripts/backtests/prospects_2028/PLAN.md, revision 1):** Fable reads the plan before any
  scored run. Looks 1–3 and 5 can run before January; Look 4 and the stars-only hit baseline wait for jan_ideas_lab
  test 5.
  - **Dec 26:** test 5 (recruiting rating) was scored early and failed, and Fable keeps the freed prospect places empty. As I read it, **Look 4 then waits past 2027 too:** it needs one of those places and it uses the recruit rank. (Claude's reading; Fable to confirm.)
- **Scored Dec 21, none passed (REGISTER); its left-out spread block was run Dec 22 and passed.** Kicker "where drives stall" lab (owner, Dec 21): scripts/backtests/k_drive_stall/PLAN.md, shadow. 3 looks:
  fourth-down rate, red-zone stall, component model. The bar is within-week pair order, with bias-matched MAE and raw
  bias as guards. Scored 2002–2025, with 2026 as the holdout after Week 18. Fable reads the plan before the run.
- **Quota league's playoff pairs (found Dec 21):** the regular-season playoff simulation re-seeds it when Sleeper's setting is on (2025 and 2026), but its 2025
  bracket kept bracket order (2023 and 2024 too, setting off). See this year's Week 16 pairs, then decide; it shifts that league's title odds next fall.
- **Season-moments check:** run `tests/site/check_moments.mjs` on main after every January merge, and re-date `moments.mjs` when the stats move to 2027.
- **One NFL schedule per season (found Dec 23; branch `sched-by-season`, on top of `in-between`):** merge after Week 18 and before May. From May to the Tuesday after Week 1 the league is on the new season and the stats on the last one, and the
  page kept only one season's schedule: in Week 1 of 2027, in a league that starts a D/ST, Scout and Projections would ask Sleeper for the two in turn, about 28 times a second. The four real leagues read the same today with and without it.
- **Before the Classic look's code goes:** `newlook.js` needs a second try in every page's head. A page that loses that one file today falls back to the old look; without the old code it would break.
- **The site's styling comes from one outside address** (cdn.tailwindcss.com), built in each visitor's browser. When it doesn't answer, the page has no styling at all. A built sheet kept with the site (64 KB for the hub) would end that and load
  faster on a phone, for one more build step after each change. The owner's call.
- **The `safari` job in site-checks.yml** doesn't fail the run yet; take `continue-on-error` off once it has passed a few times.

## 12. Trade calculator, picks and the Draft Board (tests of Dec 23–24)
Nothing here needs a fit: every number is on file, each with its plan in scripts/backtests/. What's needed is a reviewer's read of those tests, then the owner's yes or no on each.

**Gemini reviewed these tests on Dec 24 (`january_tests.zip`): the order of plans and results is clean, no sign of a test seeing its answer.** Ready in January on the owner's go-ahead: J54, J53, J51, J50, J47 (e), J55 and J59. The owner's decision: J52 (keep thirds, not the lineup's rank, and the card replay first) and J56.
On J56 it would wait for this spring's trades, or cap the 1.01 at "KTC's own 1.22×, not 1.30×". Those are the same price said two ways: 1.30 × KTC's *Early 1st* is 1.22 to 1.23 × *the page's line* at slot 1 (8,458 against 6,897 on Dec 23), KTC's own slot list. What's built is already that cap; the 9 trades alone
would say 1.36 × the line, about 9,380. Taking 1.22 × Early would give 7,937, under KTC's own list. So the choice left is January or after the spring's trades. Say so in the next brief.

**Retested on Dec 24's live version** (owner, that afternoon; branch **`calc-january-2`**, on main a7d2add, replaces `calc-january`). Two of the five changed. **Gemini confirmed both, and the one corrected sentence, that evening (`january_retest.zip`): no blockers, ready for Jan 10.** On GitHub since then, not live; J56's timing (January, or after the spring's trades) is the owner's:
- **J56:** the 1.01 gets its own price only once the draft order is final (`orderFinal`). The first version gave it to whoever was projected there, in October too, and all of its evidence is on slots people already knew. One of the trades in the first replay had a pick like that: it was shown at 1.01 and couldn't land there.
- **J59:** the "which source fits your league best" box names no source any more. Its coin flip was the wrong yardstick (a random superflex league with 20 trades got a name 17.5% of the time), and leagues don't lean at all (scripts/backtests/source_fit, one look, filed first). N213 is retired.
- **Replay again,** 57 trades of the owner's four leagues, live against the new one, as of today and as January will look: no call changes in 114 sides, a side's score moves 0.22 on average, all of it J54's. The first replay's three: two sat on a line at Dec 23's prices, the third was the pick above.

**Built on branch `calc-january-2`** (one commit each, tests in check_calc_picks parts D to H), but for J52. **They move grades or values, so they go together, in this order, after one card replay with each alone and all at once** (scripts/log/card_replay.mjs; then check_calc_picks and check_arch_cal):
1. **J54, Auto off for KTC:** KTC grades at 1.00 in every league (league_rate, adj_year). The settings are the owner's (P15).
2. **J52, a future first by the third its team's lineup is in,** instead of Mid for everyone, and **J51,** the ⚑ for thin lineups only (future_firsts).
3. **J56, the 1.01 at 1.30 × Early once the order is final** (slot_price). It didn't pass as filed: people paid more than the plan allowed for. The owner's call with a reviewer's, not a pass.
4. **J53, the offer check's line,** last, because it reads the grades the first three change (offer_line). Re-run its report on the final settings before setting 44 / 36.

**Display only, any time after Week 18:** J47 (e), a likely price a year out on the player card (branch `price-range`); J55, who might still be there: live since Dec 24 as the Draft Board's Odds view, by another chat's build, so branch `still-there` is done with.

**Its own check first:** J50, team types between seasons by the lineup (`winter_types.py --jan`, once the 2026 season is over). **With Roster room:** J49, the trade card's roster points before the rookie draft.

## 13. The 2011 floor (owner, Dec 28)
**The rule (CLAUDE.md rule 5).** Owner: "start doing 2011 onward. That obviously leaves us with less players but a more modern era of football" / "make 2011 the floor".
No lab, backtest, model fit or check trains on, grades on, picks a form on or is judged on a draft class or an NFL season before 2011. An earlier season is read only as an input
to a 2011-or-later row. Pages that only show history (the Stats tab, back to 1999) keep their seasons. The reason on record, and what is on record against a clean
break at 2011, are in NUMBERS N236. No model, number or page changes with this; live numbers wait for January as always.

**What changes before anything runs** (plans and their scripts amended together, Dec 28, before any run):

| Item | As filed | Under the floor | Where |
|---|---|---|---|
| J1 sell table recount | base seasons 2000–2025 | 2011–2025 | `scripts/age/build_sell_table.py` (default), JANUARY_RUNBOOK step 7, NUMBERS R60 |
| J2 WR and J4 TE next-year tests | 2000–2024 graded (25 seasons), walk-forward from 2005 | 2011–2024 graded (14), walk-forward from 2016 | `scripts/backtests/jan_age/PLAN.md`, `jan_age_lab.py` |
| J11 QB next-year line | fits and base rate on 2000–2024 | on 2011–2024 | the same plan, `scripts/age/next_year_qb.py`, NUMBERS N145 |
| J3 missed-season veterans | s = 2001–2024, walk-forward from 2006 | s = 2011–2024, walk-forward from 2016 | `scripts/backtests/jan_age/j3_missed_season.py` |
| Questionable tag: the share who play (section 7) | injury reports 2010–2025 | 2011–2025 | section 7 |
| F3, a 2009 first class for the prospect models (February) | a test | struck | NOTES F3, `scripts/backtests/p04_years13/PLAN.md` |
| Shared Year 2–3 update (a draft, not filed) | cites 1999–2010 for its next-season half | those figures don't count; step 6 needs a new reason or goes | `scripts/backtests/y2_shared/PLAN.md` |
| 2-year starter odds check on the 2026 season | a model trained and judged on base seasons from before 2011 too | **on hold: the owner's call** (refit from 2011 as a new look, or drop it; a refit could first score about base season 2017, with five training seasons and a two-year outcome) | `scripts/backtests/outlook_lab/JAN_PLAN.md` |
| The January refits of the Dec 22 tools (section 7; `main`'s stack_lab/README.md) | `sched_edge_v2/se_final.py` fits from 2002; `kdst_v2/forms.py fit` from 2000 | **must start at 2011, or the owner states an exception** (NUMBERS R77, R78) | section 7, `main` |
| The weather refit (J45) | counted on 2000–2026 (kickers 2004–2026) | from 2011, or a stated exception (NUMBERS R79) | `main`'s weather labs |
| `main`'s rework rows R66, R67 and R70 | develop on 2002–2013 and 2000–2017; R70 is fit walk-forward with no start year written | start at 2011 (NUMBERS R77, R78) | `main`'s NUMBERS |
| `main`'s R68 (kickers under a retractable roof) | one step left: H1 as frozen on 2026 Weeks 16–18 and 2027; the frozen weights were fit from 2000 | **the owner's call:** keep the frozen form as an exception, refit from 2011 (a new form), or drop it (NUMBERS R77) | `main`'s NUMBERS |
| `main`'s R69 (D/ST QB hits) | already ran on 2007–2017, failed, closed Dec 26 | stays closed; the floor doesn't reopen it (NUMBERS R81) | reviews/fable_inbox.md |
| F11, a rebuild and refit of the prospect models from the 2009 class | a February item | struck, with F3 | NOTES F11, `scripts/predraft/build.py` |

**What it costs the age tests** (corrected Dec 28 after the checker's review; `scripts/backtests/jan_age/PLAN.md` has the figures). 14 graded seasons where the plans
had 25, and 9 walk-forward seasons where they had 20 (J3: 24 and 19). Results already on file for 2011–2024 say more than "a gain is less likely to clear 0":
- **J3 can't pass as filed:** lab 50 scored the same rows and model on 2011–2024 and failed (90% −0.0540 to +0.0231).
- **J4 will probably fail its band** (80%+ said 88, did 80 on 2011–24), and **J2's candidate A** the same way (85%+ said 91.3, did 83.1).
- **The QB formula's edge over PPG alone isn't clear of 0 on 2011–2024** (−0.0086, 90% −0.0203 to +0.0027; it came mostly from 2000–10). J11's rule rests on base
  season 2025, so it is the least affected.
- **The Dec 12 settlement** (pass bar pooled on 2000–2025, the 2011+ band sets the display cap) now has the bar and the cap on nearly the same rows.
- **The owner's call:** drop J3, J4 and J2's A, or run them knowing the likely answer. No bar is loosened: that would be choosing it after seeing the result.

**Unchanged, and why.**
- WR EPA (JANUARY_SPEC), the label switch, the challengers, the refit, challenger M's gate and the Hold test already run on classes from 2011. College seasons before
  2011 are inputs to those classes.
- The weekly projection model trains from 2013 (NUMBERS N1) and the finish ranges are built from 2016 (N20).
- The live sell table (2015–2024), the WR formula (from 2011, N72) and the pick-odds table (classes 2015–2023, N69) hold nothing from before 2011. The pick-odds
  table's first class becomes 2011 at the January rebuild (NUMBERS R75; NOTES F7).

**Live numbers that do reach back before 2011** (not changed now; on the rework list). The live code is on `main`, which this branch is 513 commits behind; my first
search read this branch only and missed four of these. The checker found them:
- **The kicker formula `K2_W`:** fit on 2000–2025 (R77).
- **Schedule Edge `SE2_W`:** developed on 2002–2013, fit on 2002–2025 (R78).
- **The weather table that moves Proj** (`data/weather-effect.json`): 2000–2026; the kicker share 2004–2026 (R79).
- **The K and D/ST range constants:** every season from 1999 (`ranges.py` `kdst_constants`; R74).
- **Rookies 2.0's form** was picked on the 1999–2010 classes (R80).
- "Keep" decisions that used seasons from before 2011 (from 1999 or 2002; P12's Dec 23 check from 2004): N17, N144, P11, P12 and the live age curve (lab 53, base seasons 1999–2024). P13's Dec 23 check on 2004–2017 showed nothing either way; it reruns in January with `main`'s R67, on 2018 on; the kicker and D/ST labs weren't read line by line (R76).
- The Rookies 2.0 career number's part for the season under way was worked out on 1999–2010 (R80). `main`'s J63, a 2027 idea, rests on rookies of 1999–2023 (R80).
For the kicker, Schedule Edge and weather numbers the choice in January is the owner's: refit from 2011, or state an exception. **For the kicker weights there is now evidence (Dec 28, `scripts/backtests/proj_dec28`): on 2016–2025 the weights fit from 2011 are no worse than those fit from 2000 by more than about 0.14 pairs, so the weights can be refit. The form's inputs were picked on seasons through 2017; whether that form stands is still the owner's call. The live D/ST formula needs no exception: its weights were fit on 2016–2025.** Schedule Edge and weather are untested from 2011. The kicker's spread and dome weights
were steady across eras; its own-pace weight was not (0.005 on 2000–2012, 0.327 on 2013–2025).

**Row numbers.** `main`'s NUMBERS already has N233, N234 and R65–R72 for other things. This branch's floor rows are N236 and R74–R81 (first N235 and R73–R80: N235 is PR #4's on `rookies-beta-recency`, and the board had R74 as the next free row). "NUMBERS R65–R67" in section 7
means `main`'s rows (Role Forecast v3, Schedule Edge v2, the kicker formula).

**Finished labs that used earlier classes or seasons.** Their files stay as filed. What they found before 2011 no longer counts for or against anything:
- `p2_refine` and `p2_more` (Dec 28): the 2005–2010 lines, test 6, and the stand-in for test 7 in both (`ds`, `logit`, `ys_un`, `ys_cap`; `pool`, `no_nf`,
  `rounds`). No verdict changes: no look in either lab failed
  only on those. The three averages that passed `p2_refine` still pass tests 1–5, all on 2011–2023; that is now five tests, not six.
- `dec24_day` (1999–2010 and 2005–2010 classes): challenger M and today's Year 2–3 update "held" on 1999–2010 (parts R1 and S1), forms were picked there
  (part S: the shared Year 2–3 form in `y2_shared/PLAN.md` is that pick), and one gate was passed there (part T2). M's January gate
  (`y2_unified/FREEZE.md`) is on 2011–2023 and the 2024 class, so it stands on its own; its support from 1999–2010 is gone.
- `prospect_scouts` (its unseen check on 2004–2010, and look B), `prospect_unified` (1999–2010 as a tuning choice), `qb_change_lab` (2000–2024), `outlook_lab`
  (from 2004), `waiver_report` W1 (2006–2025), and the kicker and D/ST labs (scored from 1999 or 2002 to 2025).

**What replaces the older classes as the untouched check:** the forward-in-time view, and each new class or season as it finishes (2024, 2025 and 2026 this January).
The era check inside 2011 on (2011–16 against 2017+; NUMBERS R64) stays.

**Where I'd look hardest for my own error:** the first list came from a search of this branch for years before 2011. This branch doesn't hold the live code, and the
checker found what that missed on `main`. Neither of us read every lab script on `main` line by line, so there may be more old windows. A window set by a variable
with no year written beside it would not show up. `main`'s own CLAUDE.md, README and METHODS still carry the old rule 5 until the January merge.

## 14. Weekly projections: what looks worth the time (Dec 28; the owner approved the worth-the-time list the same day)

Owner, Dec 28: "Run through our projections January list as well to see what is and isn't worth our time." The list was read from this file, REGISTER, the runbook and
`main`'s NOTES and NUMBERS (R65–R72, J-items); the evidence lines below were checked against those files. Nothing here was run. Odds are judgments, not measurements.

**Owner, Dec 28, after reading the list:** "I would do the things that are worth it. I'm in the playoffs and can use the projections. Particularly if they are more
accurate than what sleeper is saying. Check to see if weather is included already or not in projections."

How that is read here (the owner can correct it): the worth-the-time list is approved, and whatever on it can be done honestly before the season ends is done now, on
branches, each held for his `push`. It is not read as opening 2026 Weeks 16–18 (they stay unseen until Week 18 is final), as dropping the plan-first rule, or as a `push`.
The not-worth-the-time list is not run; it stays a recommendation to strike until he says strike.

Two things the first version of this reading left out (the checker's second pass, Dec 28). **First, his goal is this year's playoffs, and the consensus build is the
only item ready to help with them.** Second, CLAUDE.md lets no model or number change reach `main` before Week 18 ends. He lifted that for the consensus by name. A
"plays N%" note from active odds, new start / sit odds, a change to the ranges or to the Cheat Sheet's chance to play would each break it too, so **each needs his
plain yes of its own** before it is built for `main`; testing them on the notes branch does not.

**Weather: yes, it has been in the shown number since Dec 23** (scripts/proj/wx.py; NUMBERS N203, N205, N206). Within 36 hours of kickoff, in a game outdoors, Proj is
multiplied by a percent for the position (QB, RB, WR, TE and K; not D/ST). The live file for Week 16 carried it for four teams (HOU and PHI: QB −9.4%, WR −8.5%, TE −6.9%,
RB −2.3%; GB and CHI: QB −3.7%, WR −2.9%). Earlier in the week it is not in yet, and the Weather tab says so game by game. With the consensus on, some of it may count
twice (the experts' late ranks already lean on the forecast). How much can reach the number: lowering the experts' points by 1 on the 48 ranked fixture rows moves the
shown number by 0.37 on average (0.40 at QB and WR, 0.31 at RB, 0.46 at most), so a bit over a third of what the experts took off, up to nearly half. Whether they did
take it off is untested. [First written as "at most about a third"; corrected after the checker's second pass.]

**What can run before Week 18 ends, and what can't (Dec 28).**

| When | Item | Why then |
|---|---|---|
| Now, built | The consensus with team context (`consensus-team`) | Built, checked twice, fixed. On the same games it leads Sleeper by 1.4 points of close start / sit pairs, where the page leads by 1.1 today. Waits for `push`, the publisher's permission (the owner's) and Gemini's pass |
| Done Dec 28 | Active odds for Questionable players, Stage A | **Passes** (active_odds_lab/README.md): 2,882 Questionable player-weeks, 2020–2025 and 2026 Weeks 1–15, Weeks 16–18 cut out unseen. Starters played 85% after a full practice, 71% limited, 49% with none. Nothing on the site changed. The amendment that let it run was not seen by a checker first |
| 2027 | Active odds, Stage B (the number × the odds) | Can't be graded on the past: Sleeper's archive keeps a number for 5–12% of the Questionable players who sat. It needs a season of the site's run logs, a cutoff in `run_proj_effect.py`, and to be pointed at the number the page shows |
| Built Dec 28 on the owner's yes, live Dec 28 (be259bd): caps raised, divisors stay | Start / sit odds: the 70% cap and the divisors | A shown number known to be off; the order of players doesn't change, so it helps how sure to be, not whom to start |
| Done Dec 28 | Ranges: re-check around the consensus number | **They hold** (proj_dec28/out/ranges_cons.txt, report only): players with a stat line, 19.8% / 23.1% under / over before and 20.2% / 22.4% now on 2022–2025. The repair of the older faults (J60, the TE and WR floors) is still January's |
| Built Dec 28 on the owner's yes, live Dec 28 (be259bd): passed its rules | J31 the Cheat Sheet's chance to play moves between builds | Its filed test (the average of several fits) uses old seasons, not Weeks 16–18, so it can run now. [First listed under January: corrected after the checker's second pass.] It changes a shown number |
| Built Dec 28, live Dec 28 (be259bd) | `carry_over` and a mid-week team change | A bug fix; allowed during the pause |
| Done Dec 28, live Dec 28 (be259bd) | The contradictions between the files | Wording |
| January | The refits with 2026 in, and J30, J39, J42 with them | They need the finished season |
| January | J67 `last_snap` | It changes our model, so all three mix models must be refit around it. Doing that now means doing it twice, for about a quarter of the consensus's gain on the number before, and less on top of the consensus. It goes in with the refit only if it passes its January check (j67_jan) |
| January | S4-fresh, J29, "expect next", J34 part A, J45 (a) and (c) | Each is graded on Weeks 16–18 or on the whole of 2026 |
| 2027 | ESPN (J24), props | A season of logs, or 2026 as the unseen season |

**Three yardsticks from the record.**
1. **What has paid is new information, not new settings.** Passed: team context (−0.15 squared error), the expert consensus (−0.14), `last_snap` (−0.036 before the consensus; −0.012 [−0.030, +0.004] on top of it, 2022–2025). Failed: the week of
   the season, counting startable players twice, a lighter QB penalty, the penalty by rows, six curved inputs, about 25 of Gemini's forms, PROE, aFPA, aDOT.
2. **The correction sits on top of our model and takes back most of what a change to our model adds.** Training on no-stat games was worth −0.013 with the mix on top;
   `last_snap` in our model and the correction is −0.036, in the correction alone −0.015 (both Dec 25, before the consensus).
3. **Anything expected to move the page by less than about 0.02 squared error is too small to matter.** The live form's own score moved by 0.004 to 0.016 between the
   Dec 25 printout and Dec 28's (proj_dec28/README.md, point 3): a move in our own model between two copies of the data, not noise on the same rows. In MAE, a pure 0.05
   shift in level buys 0.0075 (section 7), more than several items on the list. [Reworded after the checker's review, Dec 28: first written as "can't be told from a rerun".]

**Worth the time** (in this order):

| Item | Why | Size or odds on file |
|---|---|---|
| The refits with 2026 in: the three mix models, Role weights, the next-game step, kicker weights from 2011 | Required. J30 (old team codes: 2,184 of 70,007 training games lost), J39 (neutral sites), J42 (two-way players) go in with them: bug fixes, no look | — |
| S4-fresh: the consensus build on 2026 Weeks 16–18 and 2027 | The only fair test it will get. It needs the number the page would have shown without the ranks in each run's log: the build did not keep it until the checker's review (field 11 of data/projlog now does). S4-early, the ranks by the day of the week, is mostly answered by the checker's test (proj_dec28/weekday): file it; only Sleeper's midweek numbers are left for the logs | Not a look if it is graded as filed |
| J67 `last_snap` | **Kept, to be checked again in January (owner, Dec 28: "Keep it for now and we'll check it again in January").** On the page's number it is now under yardstick 3, so it no longer goes in on the Dec 25 pass alone. Plan, pass rule and code filed Dec 28 (scripts/backtests/j67_jan/PLAN.md): 2026 by itself at least 0.02 lower, all five seasons' range below 0, no position worse, pairs and bias-matched miss not worse. One run, after Week 18 is final and before the mix refit. (Filed Dec 25 as new information, 8 of 8 seasons before the ranks.) Score it against the number the site shows then (with the consensus if it is on): its gain was at WR and TE, where the consensus gained too | Filed Dec 25, no ranks, 2018–2025: −0.036 [98.75% −0.058, −0.015]. **The page's form (ranks in), 2022–2025, 23,144 player-games, Dec 28: −0.012 [95% −0.030, +0.004], 3 of 4 seasons.** Same rows and data without the ranks: −0.031 [−0.052, −0.010]; the ranks take away 0.018 [0.008, 0.028] (r2_last2/out/why.txt). All eight seasons −0.021 [95% −0.037, −0.006], but 2018–2021 has no ranks, so that is not the page's number |
| Active odds for Questionable players, Stage A then B | The one thing no source in the mix knows: who plays. It moves the numbers a manager acts on. B only if A passes; the double-discount check first | 85% and 65% (REGISTER) |
| J24 ESPN as a third source | A new source, a plan on file, 2026 unseen. After J67, and on top of the consensus if it is on: scored against the number shown then and on what ESPN showed at build time; expect less than on the old blend, since the consensus gained at the same positions | WR −0.021, TE −0.024 MAE on the old blend. 45% is the first checker's own estimate (Opus 5.6, Dec 28), not a number from the files |
| Start / sit odds: the 70% cap and the divisors | A shown number known to be off: 75–82% observed at gaps of 5+, and the divisors were fit on our number, not the page's | Section 7 |
| Ranges: re-check around the new number, with J60 and the TE lower tail in one plan | Known to be off: counting every game he was on the field for, 28% of weeks fall under a floor meant to hold 20% (all positions together); for QBs and TEs the fault is at the top, 23–24% over a ceiling meant to hold 20%. Re-checked around the consensus build on Dec 28 (it holds about as well as before; the repair is still due). [Corrected after the checker's review: first written as a QB floor fault] | J60 failed its own rule; needs a new plan |
| J31 the Cheat Sheet's chance to play moves between builds | A shown number that moves with no new stats: 1.1 points on average, 7.4 at most | NOTES J31 |
| J34 part A: the lines as they stood on each build day | An audit, no look. The model learns from closing lines and builds on Tuesday's, 0.73 points a team apart on average | — |
| J45 (a) and (c): weather shares refit on the number shown now; showers counted as the lab counts them | The shares were fit to what the Dec 22 number still missed. Friday's expert ranks may already carry the forecast, so with the consensus in the weather step may count some of it twice: untested | −0.036 [−0.089, +0.022] on the shown number when it shipped |
| Weekly Report "expect next": refit, one check on 2026, then build; J44 (a) | Passed 9 of 10 seasons | −0.080 [−0.142, −0.015] |
| The old Out tags on Tuesday (J29) | A live hand-set rule with no test; the data is logged. Small sample, so expect a weak answer | 31 players so far |
| Props: keep the log running through 2027, touchdown prices too; the Jan 10 grader after its QB fix | The books are the best outside source in the research, and one season of logs is the price of testing it | Raw: pairs 56.6% against 48.7%, 357 kicker games, two weeks |
| `carry_over` and a mid-week team change | A bug: 18 of 619 players had changed teams by Week 15 | Section 7 |
| Cleaning the eleven contradictions between the files (below) | Wording only; otherwise January runs from stale lines | — |

**Not worth the time** (recommend striking):

| Item | Why |
|---|---|
| WR garbage-free target shares | −0.0068 MAE on our number; about 0.3 of that reaches the page, about −0.002 MAE. That is MAE and yardstick 3 is squared error: by the consensus build's own ratio it is about −0.02 squared error, at the line and not under it. The reason to strike is that it is small and part of it is lost in the mix. [Corrected after the checker's review: the first version set an MAE against a squared-error bar] |
| P1 × 0.75, R4 alpha 10, R2 last 3 to 2 | −0.004 and −0.001 MAE; P1 is a level shift, which bias matching exists to catch; three files disagree on whether they run. **Closed Dec 28 (owner: "drop them").** R2 was tested first, 2018–2025, 42,514 player-games: on top of `last_snap` it adds −0.007 [95% −0.023, +0.009]; on the page's form alone (2022–2025) R2 by itself is −0.013 [−0.032, +0.006], so it stays closed whatever happens to J67 (r2_last2) |
| The snap-rows look (train on every offensive-snap game) | Worth −0.013 with the mix on top; its odds were cut from 60% to 25%; its grading set (step 0) is already what stack_lab grades on |
| J7 the betting-line step | 30% by its author; the mix already reads the lines; needs three other items first. Keep J34 part A, which is the useful part |
| J64 (our number and Sleeper's 3+ apart) | 10% by its author; the page ran 0.30 high where our half ran 3.15 |
| R67 kicker season weights | Run early Dec 23: none passed, "the premise was overstated". The refit from 2011 already gives own pace more weight (0.29 against 0.19) |
| R70 D/ST spread shrink | **Two positions.** Builder: strike; the order of D/STs doesn't change and a related refit failed on 2018–2025. Checker (Opus 5.6): wait, don't strike; the shown points are about an eighth too wide (a projected point is worth 0.87), which matters where a D/ST is set against other positions. The owner's call |
| R65 Role Forecast windows | 2, 6 and 10 games land within 0.002 PPG of 4 |
| R66 Schedule Edge pulls | Designed on 2002–2013, which the floor rules out; needs a new plan or goes |
| "Teammate out" from the reserve list (2028) | Team context has read the reserve lists since Dec 24 |
| J35 Questionable teammates | Under 10%, and the test can't see it |
| Drop `baseline_ppr` (slot 4) | A removal test: no gain possible on the page, and no plan on file |

**Wait** (no work now): R68 retractable roofs (scored as frozen on Weeks 16–18 and 2027, nothing to do); R71 kickers against props and props in the mix (a season of logs);
J45 (b) heat (can't matter before September); J37 wind gusts (log only); blend weights and the weekday fit (2028); the league-scoring gap (slot 5: no plan or evidence on
file, so it can't be judged); ± xFP label width (slot 3: likely to pass, changes little); J62 one plain weight for the next-game step (as good on average miss, behind on
squared error: the owner's call, simpler against slightly better).

**Left off the first list (found by the checker, Dec 28; each checked against the files):** active odds Stage A with role and body part (REGISTER slot 6, 35%): run Dec 28 with
the plain Stage A, and both passed. R74, the K and D/ST range constants, which reach back to 1999: rebuild from 2011 and compare coverage, with the ranges item. N221, a hand-set
number in team context (a teammate's normal share) with no source: due with the team-context refit. The QB start / sit words at 11.2 (runbook step 14): 2026 is its first
unseen check, so it runs as filed. J45 (d) to (f): stop or repoint the WR rain logger, one stadium with empty hours, a high chance with no amount: small fixes, no look.

**The owner's calls the floor already left open, unchanged:** the K2 form (level with the formula before it on 2016–2025: I'd keep it and refit the weights from 2011);
Schedule Edge and the weather table from 2011 or an exception (section 13); R68.

**The looks, counted by the year each is scored (REGISTER: "a look counts in the year it's scored").** Scored in 2026 and so outside 2027's eight: active odds Stage A and the ranges re-check (both Dec 28). For 2027 if the rest runs then: J67, ESPN, the weather shares refit (J45 a), the start / sit odds and the ranges repair (J60 with the TE and WR floors): five, three left of eight. Active odds Stage B needs all of 2027's run logs, so it would be scored after that season and is not a 2027 look. Any of the five scored before January 1 comes off 2027's count. [The first count said six and left out J45 (a); the second said seven and counted by the year filed; corrected after the checker's second pass.]

**J68 (filed Dec 28 2026, from the `carry_over` fix; a bug, no look): a traded player is projected on his old team until he plays for the new one.** The builder takes his team, line and opponent from his last game. In the logs of Weeks 13–16 (36 runs) it hit two
players, once each; one was 5.35 from us against Sleeper's 3.7. Also three players in the Dec 28 file have a number of ours while Sleeper has them on no team. The fix touches the inputs (his shares were earned on the old team), so it goes with the refit.
**J69 (filed Dec 28 2026): the Cheat Sheet's rest-of-season model reads 2015 on.** Whether it should read back to 2011, the floor, is open: new weights would have to be fit with it. The J31 test keeps today's window so that it changes one thing.

**Contradictions between the files (found and cleaned Dec 28; wording only; on this branch and `dec28-fixes`). Two are not settled by wording and are the owner's ((3), P1 / R4 / R2, was settled the same day: closed): whether 2026 can decide the garbage-free shares on its unseen weeks, or only veto (5; section 14 recommends striking the item); and which items take the free slots (6). As found:** (1) the runbook step 11 (first written here as 23) still refits J17 / R33, which section 7 drops; (2) this
branch's runbook step 5 (first written here as 17) and NOTES still give J7 the "4 of 5 weeks" rule, which is stopped; (3) P1 / R4 / R2: the runbook scores them, `jan_prework` re-scores them, section 7
stops "retesting P1–P3"; (4) ESPN at QB: section 3 says WR / TE / QB, REGISTER drops the QB shift; (5) garbage-free shares: REGISTER calls 2026 unseen, but "5 of 5 seasons"
from a 2022 start means 2026's played weeks were scored; (6) REGISTER fills the eight slots while J7 claims one and J67, J60, J45 and R65–R70 have none; (7) `main`'s NUMBERS
still plans R69, which is closed; (8) Lab F reads as still to run in two places and as failed Dec 18 in two; (9) the kicker drive-stall lab reads "January, shadow" and
"scored Dec 21, none passed"; (10) the runbook still runs the WR rain grader, which N133 retired; (11) team context's 2026 veto is −0.046 in REGISTER and −0.040 in NUMBERS.

**Where I'd look hardest for my own error:** the list was compiled by a second agent reading the files; I checked the lines I lean on (J67, the snap-rows note, J24, J7, J64,
R67, R70, J31, the garbage-free share, the slots), not every line. "About −0.002 on the page" for the garbage-free shares is 0.3 × 0.0068, my arithmetic, not a run. The
weather double count is a reason to test, not a finding. Verdicts on items with no plan on file (slots 4 and 5) rest on that absence alone.

## 15. Rookies 2.0: the January list, looked at early (Dec 28)

Owner, Dec 28: "Take a look at the rookie 2.0 model. See if you can make it more predictive. Look at it from all angles. Check things on our January list for it." Nothing found (scripts/backtests/rookies_v3/README.md); the tab stays as it is.
- **PR #4 (late games weighted more at QB and TE, N235):** the 2024 class can't settle it. If it is exactly right it clears a fair margin 11% of the time at QB and 13% at TE (luck 3% and 6%). QB and TE together over three classes: 57% at best (luck 10%). Builder's advice: hold it, and grade both together once 2024, 2025 and 2026 have finished, January 2029, by a rule and margin filed before any 2024 row is opened. **The owner's call.** [Corrected after Fable's check.]
- **R80, healthy or played games:** rechecked on 2011-2023; no difference shows at any position. Keep what ships.
- **J63:** not for this tab. For Year 2-3, the evidence from 2011 is 26 of 35 hit at 75% and up, given 87%.
- **Still to do in January:** rebuild and regrade the tab after the prospect refit, M and the shared Year 2-3 update, since it is built on them; move `NOW` in rookies_v2/build.py for the next class.
- **By position (owner, Dec 28; scripts/backtests/rookies_v4/README.md):** no position passes. **A weak lead, not shipped:** backs picked after 100 with 10+ a game as rookies (11 since 2011, 0 hits against 3.4 expected). It holds only near that pick line and at 14 and up, and two just missed. No work planned; look again as classes finish. Fitting on Years 2-4 can be tried once the 2023 class's fourth year is final.
- **A second order, "What's next" (owner, Dec 28; scripts/backtests/rookies_v5/README.md):** a plain line on draft-day odds and points a game, fit to his next years. TE cleared the rule by a hair, WR and RB lean the same way, QB keeps today's order; the plain line itself fails the rule everywhere. Overtaken by the next item. [Corrected after Fable's check.]
- **Odds over Years 2-4 on the tab (owner, Dec 28; branch `rookies-whats-next`, rookies_v2/PLAN.md Amendments 6 and 7):** lined up with guide A's current target, so the two can be compared.
  - **What January can grade:** the 2023 class finishes Year 4 on Jan 10, so it is the first class held back from this fit that can be graded on Years 2-4. Not untouched: earlier labs read its Years 2-3. **The 2024 class finishes Year 4 in January 2028**; until then it can only be graded on Years 2-3.
  - **Rule to file before opening either:** one number pooled over the positions, with a floor below which the change comes off, and the chance that one class could show it. One class can only fail to contradict it.
  - Then: refit on classes to 2023 (`LEARN`); let current.py run before a class's fourth game (it stops now on `own.min() >= 4`); recheck the 70%+ bands.
  - Against guide A's scores: his 2022 and 2023 scores came from an older model with a Years 2-3 target. The 2025 class is the first fair comparison, finished January 2029.

## 16. The 2.0 pages replace the originals (owner, Dec 28)

Owner, Dec 28: "Yes. Update the 2.0. In January, we will double check our work and 2.0 will replace the original model." Until then the original prospect and rookie models stay as they are and the work goes into the 2.0 pages.
A draft of what the swap needs. Fable reads it at the first checkpoint (section 3), before any run.

**It changes earlier decisions, so settle these first:**
- **The label.** Section 1 (Dec 20) defines a hit as one season at the mark in Years 1-3. Prospects 2.0 means the best two of Years 1-3 averaged; Rookies 2.0 means the best two of Years 2-4 averaged (QB: best one, both pages). The 2.0 labels win, so sections 1 to 3 need rewriting before step 2, and the challengers need judging on the new label.
- **The refit of the originals** (P-04's Years 1-3 switch, challenger M, the shared Year 2-3 update) is only worth running where something still reads the original after the swap, or as the yardstick 2.0 is checked against. Go through the list one at a time. **Struck Dec 30 by the owner** (the note at the top).

**The double check, shown to the owner before the swap:**
- **Prospects 2.0 against the original.** On record: 2.0 puts best-two hits in order slightly worse than the live odds do (AUC, classes 2011-2023, each held out: WR .822 v .833, RB .863 v .870, TE .869 v .884) and about as well as plain draft order (.820, .857, .877). QB is the same model on both. So today the case for it is the better question and one meaning across pages, not better picks.
- **Rookies 2.0 against the original:** the same rookies, the same weeks, each graded on the label it claims and both graded on Years 2-4; the 70%+ bands; the 2023 class (section 15).
- An independent second build of both, Fable's check, Gemini's pass, then the owner's `push`.

**Found the same night, before any swap:**
- **Hits are counted guide A's way** (owner, Dec 28: "Align our prospect model to how [guide A] counts its "hits". I would still like a matrix that shows a career-long hit rate as well ... just to add context to a player."). Prospects 2.0 already does both: best two of Years 1-3 averaged, 7+ games, Weeks 1-17, and beside it a matrix of any season of his career. One difference: tight ends get 1.5 a catch here, 1 there (owner, Dec 28: "keep tight ends at 1.5"). Both have to come along in the swap.
- **Receiver needs a different sort first.** Sorted by its 14+ odds, as now, Prospects 2.0 orders receivers worse than plain draft order (-2.4 pairs [98.75% -4.5, -0.7], prospect_rank/README.md). The same odds sorted by the points all six marks add up to are about level with draft order (+0.9 [95% +0.03, +1.6] with each class held out, -0.3 [-1.7, +0.8] forward in time; wr_fix/README.md, checked by Fable). The swap waits for that. **What it needs:** one sort for all four positions, picked on principle before another look (six-mark points, as Rookies 2.0 uses, or the "Proj best 2" column already there); the page says "about level with draft order", not better; for six-mark points, new 10+, 18+ and 20+ odds for every row (the file has 12+, 14+, 16+ only, and those three alone don't mend it), with 18+ (9 hits) and 20+ (3) not shown; a decision on tiers, still cut on the 14+ odds; the 2024 class's order locked before its results are opened.
- **"Early declare" is mislabeled** on both prospect models: 3 or fewer college seasons with 6+ games, or under 21.5, is 64% of receivers. Fix the words, or the flag, at the refit.
- **The 2024 class finishes Years 1-3 on Jan 10:** the first fresh class for guide A's 2024 version against ours (odds locked Dec 22). File the comparison before opening it.
- **Decided Dec 29:** one order for all four positions, his odds at the six marks added up in points (NUMBERS N255 on `two-oh-compare`); the page says "about level with the draft". Rookies 2.0 averages its four forms (the owner's yes) and moves tight ends once, after the season (the owner, on Gemini's view).
- **Three one-time reads of the class of 2024, odds already locked. Before any refit takes the class in:**
  1. Prospects 2.0 averaged with v3 at WR and RB (Years 1-3): `p2-average-january`, `p2_average/january24.py --grade`. If it holds at a position it goes to the owner, RB first; if not it is dropped there, and in Rookies 2.0's draft-day number too (`rk-v3-prior`).
  2. An August order for Year 2, our place averaged with the redraft price (Years 2-3): `year2-price-fresh`, `year2_price/fresh.py --grade24`. It held on the class of 2023 (+1.34 pairs, 80 rookies). Fable, Dec 29: confirmed, no leak; luck gets there somewhere between 1 time in 5 and 1 in 25, more than half of it is only whether he's drafted at all in August, and two rookies carry most of it. If it holds again it goes to the owner, as an order and never as odds.
  3. Rookies 2.0 averaged against picked, and tight ends' one move (Years 2-3): `two-oh-compare`, `rookies_v2/january24.py --grade`, PLAN.md Amendment 14.
- **At the rebuild:** mend the Combine forty flags (eight backs in v3's rb_inputs.csv, six fullbacks in data/predraft-rb.json), then rerun what reads them.
- **Before September:** Rookies 2.0's weekly job can't run in a class's first weeks: `current.py` stops unless every team has played 4 games (`own.min() >= 4`, from the old Years 1-3 odds). The new odds start at Game 1.
- **Weekly number, small, the owner decides:** `add_context` in build_proj.py takes Sleeper's IR, PUP and Sus tags but not Out or Doubtful; about 7 men with a real role a season, teammates move 0.10 on average. It needs a guard for last week's tag. Men listed Questionable who missed the last practice run about a point under their number: live since Dec 29 on the owner's word (a03a1a4, NUMBERS N260). Grade it on Weeks 17-18 from the log's `missed`, and try it by position (tight ends ran over their number, seen after). If the correction is refit for another reason, his age and the rank's move since Wednesday may be one look together, filed first (neon2_proj/: both lean the right way, about 0.013 each, neither passed). FFToday waits for its own logged weeks and the site's permission.

**Everything the swap touches (section 4 has the full list for the prospect odds):**
- `data/predraft-*.json`: Prospects, Profile Buckets, Draft Board, player card, strategy tags, the BUY gate (N85), the draft list.
- `data/rookie-y2.json`: the Rookies tab and site-wide badges (index.html), Profile Buckets, the weekly report, the weekly state check, the prediction logs, the workflows that write it.
- The trade calculator's Hold read sums Year 2-3 odds. Years 2-4 is a different sum: refit it in the same commit, never swap the numbers under it.
- Prospects 2.0 is a one-time file with no refresh job. It needs one, and a rebuild on real picks after the draft.
- Tier cuts, track records, "How it works", the pinned scorecard, NUMBERS. Keep the original files readable for one offseason so the swap can be undone.

## 17. Draft night: the prospect model has to be on real picks at once (owner, Dec 28)

Owner, Dec 28: "our prospects model has to be updated quickly and not several weeks later", then: "technically our draft is that Saturday night at 7. So I'd need prospect information immediately, and the updates over the next couple weeks for my other drafts."

**The clock.** The 2027 NFL draft is Thursday April 29 to Saturday May 1. The owner's first rookie draft is **Saturday May 1, 7:00 pm** (Central, assumed). Rounds 4-7 usually end only an hour or so before. The other drafts follow over the next two weeks.

**What the site does today (read Dec 28), and why it isn't enough:**
- Real picks come from one place, nflverse's `draft_picks.csv`, read once a day at 11:17 UTC (`update-ktc.mjs`, `writeDraft`), and the models rebuild at 12:41 UTC. The first morning run after the draft is **Sunday**, after the owner's draft.
- That source may not be ready even then. After the 2026 draft (April 23-25) its updater's first successful run on GitHub's record is April 30; none is shown between April 1 and 28. Its timing has moved off GitHub since (Dec 10).
- GitHub starts scheduled jobs late (65-80 minutes on Dec 8), so no schedule can be trusted inside that hour.
- **Prospects 2.0 has no refresh job at all.** The original Prospects page does recalculate in the browser when a pick changes.

**What to build (after the swap in section 16, live by April 10):**
1. **Freeze the model before the draft.** College numbers are final in January. On draft night only the pick changes, so nothing is refit and no input may wait on anything after it. New inputs that aren't known on draft night are out.
2. **The page reads the picks itself, live.** (Dec 30: from Wikipedia's page for the draft, not ESPN; see "The live source" below.) ESPN's draft feed is free and has every pick. Checked Dec 28 on the 2026 draft: its pick matches the site's for 80 of 80 players. Web pages may read `sports.core.api.espn.com` directly; the simpler `site.api.espn.com` draft address doesn't say they may. Prospects 2.0 needs the original page's recalculation in the browser.
3. **It says what it is showing:** "real picks through Round N, 5:42 pm", a mark on every player still on a projected pick, and a plain warning if the feed stops.
4. **Typing picks in as the draft goes (owner, Dec 28: "Can I have the option of updating player draft picks as the draft goes on? I think our draft board already does that").** A main way to use the page on the night, not only a fallback.
   - **Today:** on the original Prospects board a tap on a pick changes it, the odds (and every receiver's class rank) follow at once, and the Draft Board reads the same edit. **Prospects 2.0 can't:** its odds are worked out beforehand and saved in the file, so it needs the models' weights in the file and the same recalculation.
   - **A trap in today's page:** once a draft file for the class loads, every player missing from it reads "Undrafted", typed picks are ignored and the tap is gone. The file is accepted from 40 QB/RB/WR/TE picks (`MIN_DRAFT_PICKS`), and Rounds 1-4 alone held 35-50 of them in 2011-2026 (Rounds 1-3 never more than 36). So a file saved partway through Saturday would lock typing for Rounds 5-7. "Undrafted" may only show once all seven rounds are in.
   - **Order of trust:** a pick typed by hand, then the live feed, then the saved file, then the board. When a typed pick and the feed differ, show both and one tap to take the feed's.
   - **Quick entry:** find the player, the next pick number is already filled in, one tap to save, one to undo; a player can be marked undrafted. A typed real pick is marked apart from a "what if", also when it equals the board's number (today that clears the edit).
   - It moves Prospects, Prospects 2.0 and the Draft Board together and works with no signal once the page and the box are open (not after a reload). Edits stay on the device they were typed on; they don't travel from phone to laptop.
   - The nflverse file stays as the slower second source and is compared with the feed.
5. **The two weeks after:** the saved files catch up on their own (picks, KeepTradeCut and FantasyCalc values daily, rookie draft averages every two hours, already scheduled from April 25), and undrafted players drop off.

**The Draft Board's list that evening (J71, Dec 29; built on branch `draft-night`, not live until the owner's `push`).** Owner, Dec 29: "I want a filter that shows the optimized order that players should be drafted in, taking into account league settings such as tight end premium and superflex, as well as future hit rate."
- Until three real drafts of the format are finished, a rookie's price starts from an estimate (his NFL pick, the experts' last order, his position) with real drafts, also those under way, mixed in; the list is half that price and half our value, and with one QB a man slides as the room passes him. Then the usual list is back by itself, which also covers the owner's drafts of the next two weeks.
- **What to expect (J72; J71's +4% and +19% are withdrawn):** against a room that already knows the real prices, behind more often than ahead that evening. The usual list on real prices is what has shown an edge: +7.9% in superflex (11 of 13 classes), +6.3% in one QB (8 of 13).
- **It stands on items 2 and 4 above:** the list reads the Prospects 2.0 odds, half of its order that evening. On projected picks they're stale by 7 pm. The recalculated odds have to reach the board (`DLO` in draft-board.html), typed picks included.
- `data/draft-night.json` (the experts' order) is written by rookie-adp.yml from April 25. For the rehearsal run it by hand after April 1 (the file may be at most 45 days older than May 1), and once more on Saturday morning; look at its date on the page.
- The rehearsal goes on to the board: type or load the 2026 picks, check that the list, the ghost picks and "there at" follow, then put in three real drafts and see the usual list come back.
- **The NFL picks that evening (Gemini, Dec 29):** `draft_latest.json` is written once a day, at 6:17 am Central, so at 7 pm it holds Rounds 1-3 at best. Item 1 above (live picks) has to be done, or the file read again every half hour on Saturday beside rookie-adp.yml, and nflverse's delay that day isn't known.
- **That Saturday:** rookie-adp.yml reads the real drafts every half hour from 3 pm to midnight Central, but GitHub can start a job an hour late: press Run workflow at 6:30 pm.
- **January, one QB (draft_list_v2/PLAN.md, "After Fable's check", 3):** half and half against today's list on the class of 2024, one look, beside J65's own. The scorer is `draft_list_v2/jan_oneqb.py`; it refuses until the 2026 season is final, and the sign of 2024 decides. After any `draft_list/lab.py --build` run `draft_list_v2/record.py`.
- **Fit the price again in the winter after,** with the class of 2027 in it (`draft_night/build.py`).

**The live source (Dec 30, built on `draft-live`: draft-feed.js, NUMBERS N292).**
- **ESPN: not used.** Its terms, as quoted by others, bar a "robot, spider, scraper or other automated means" without written permission. We haven't read them on Disney's own page. The owner can decide otherwise; until then nothing here reads it.
- **Wikipedia's page for the draft**, through its own API, credited (CC BY-SA). On Saturday April 25 2026 it had Rounds 4 to 6 in step without a hole from 11:24 am (#105) to 4:06 pm (#207) Central; then holes up to 15 deep and 31 minutes without an edit from 4:31 pm; #254 at 5:58 pm and all 257 at 6:07 pm. When each pick was really made isn't on record here, so how far behind it ran isn't measured.
- **What that means for a 7 pm draft:** on that day's pace it would have been whole 53 minutes before. The last two rounds are where to look and type.
- **Still to do:** Fable's and Gemini's checks; after the January swap the rehearsal below on 2026's saved versions; **in April, once the 2027 page has pick rows, read one version through `draftFeed.parse` and compare every row** (the page exists since 2025, with none yet); the start time in `DRAFTS`.

**Rehearsal, by April 17:** replay the 2026 draft pick by pick through the real page on a phone, with the feed stopped halfway once; time it from pick to new odds. **Pass:** every drafted QB, RB, WR and TE on his real pick within 2 minutes of the feed, the odds equal to the model's own to 0.1 point, a hand-typed pick works with the feed off, and typing still works with only Rounds 1-4 in the saved file. A second rehearsal the week of the draft. **Not provable before the night:** how fast the feed itself moves live.
Then Fable, Gemini's pass and the owner's `push`, like any page.

## 18. Usage 2.0 on the Weekly Report (Dec 29)

A second view on Movers: who is gaining and losing work, by a forecast of usage with no points in it (live Dec 29 as 3f0bfcc; test J70, `scripts/backtests/usage_moves/README.md`). It is a beta beside the current list until the owner decides.
1. **Check it on 2026,** once Week 18 is final: list E as mended in look 13 and the QB list, by J70's own rules (PLAN2, PLAN3 look 7, PLAN8), against the Movers list. 2026's eight looks are used, so these come out of 2027's budget; file the plan first. The guards were shaped after
   seeing one 2026 list, so a pass here is a little weaker than one on 2027.
2. **Then the owner's call:** does it replace the Movers list? What reads that list has to move with it: the written column, Scout's riser and faller cards, the player card's calls, the N44 tags. Their records were graded on the old list.
3. **Refit `usage_model.json` with 2026 in it** before next season (`fit_usage.py`), and re-count the page's rates (tests/report/test_usage.py fails until they match).
4. **Tried and closed (22 versions):** garbage-free shares, usage since a teammate went out, injured reserve against out, halves, red-zone and passing-down shares, tree models. Don't reopen without new data (routes or charting in season).
5. **Shown by the paid reports, not here:** route share in season, 2-minute and long-down snaps, the coming schedule and finish odds on each card. Routes don't help the lists
   (look 10: +0.002, 3 of 7 seasons). Free pages show them in season for reading by eye (two public sites' receiver and tight end pages, a weekly targets-per-route article); their terms
   robots file rule out automatic use, and no terms were found for the third. nflverse posts them after the season.
6. **Label to check on the live report:** its trade-value record says 2020–2025. The source has no usable 2020 weeks, so it probably means 2021–2025. A wording fix once recounted.

## 19. The old look comes out (owner, Dec 30)

Owner, Dec 30: "make New layout the default for everyone", then "i'd just have everyone use the new layout and phase out the old". Built on `new-layout-default`: New layout is on for everybody, whoever had switched it off
too, and the switch stays as a way back until Week 18 is over. The page tells visitors the old look goes away after this season, so this is a promise with a date.
1. **After Week 18, on a branch of its own,** once New layout has been everybody's for the last weeks of the season. Ask the owner first whether anybody needed the way back.
2. **What goes:** the switch (More -> New layout on a phone, `#btnTidy` behind the settings button on a computer, `data-tidysw`); `dtc_tidy`, `dtc_tidy_visit` and `?layout=` in tidy.js and tidy-frames.js `wanted()`;
   the old look's own drawing. **Not simply "whatever only the old look shows"** (Fable, Dec 30): New layout stands on some of it. tidy.js builds no phone bars without `#nlBar`, opens More by pressing `#nlBar`'s own button, takes
   `#nlSheet`'s links and its search, and the settings button shows the old header's rows. The classes `tidy`, `tidy-pc`, `tidy-fr` can stay as names: the sheets hang on them.
3. **What hangs on it in the tests:** `LOOK=old` (tests/site/look.mjs, prices.mjs), check_header part D, check_tidy's parts that compare on with off (base: "off, the page is as it was"), and the "off" halves of check_news, check_outside, check_new_year L and
   check_own_leagues A and B. `LOOK=old` runs any check on the old look until then. check_tidy's on-against-off parts are also the proof that no number changed: record their last run before the off path goes, and say what later layout changes
   are compared with instead (the page before the change).
4. **If a sheet, or tidy.js itself, fails to load,** the page falls back to the old look today. With the old header gone, a phone without tidy.js would have no bars at all. Decide what it falls back to before taking it out.
5. **Not part of it:** Glass is its own switch, off by default. Whether it stays is the owner's call; nothing is decided.
6. No number may change: the same pages, text and values before and after, checked as in the build.
7. **It touches every page,** so every row in NOTES "Audit status" needs Gemini's pass again (CLAUDE.md rule 7). Plan Neon's usage for it.
8. **The old layout shows for about a second on a phone before the new one is drawn** (Jan 1 2027, the live page on a pretend phone: 402 wide, 4G, processor 4 times slower). Words are on the screen at 1.3 seconds, the new bars push the page down at about 2.2, and the page is whole at about 3. The
   movement is 0.28 by the browser's own count, where 0.1 or less is called good. Keep the page blank, or draw the new bars from the start, until the layout is ready, with a limit so it can't stay blank if tidy.js fails (point 4). Measure it again after.
9. **The Draft Board's "still there" odds count your own pick as one that could take him** (`draft-board.html` `boardOdds`, `at`; found on the redraft Draft tab by check 48, Jan 2 2027). It shows when you pick twice in a row or nearly (1.12 and 2.01, or two picks after a trade): the second pick's
   odds should then be the first's. Mended on the redraft side (`assets/js/engines/availability.js` `passing`, 3cb56f5, with a played-out test): bring the same over with the 2.0 board, before the May 1 draft. It changes a shown number, so not before Week 18 ends.
