# January decision process (filed Dec 20 2026, after Fable's second design review; before any January run)

How every January challenger is judged and in what order. It replaces the "Go" checklist's bar where the two differ:
CLAUDE.md's checklist still says *when* to run (after Week 18, on swarm/dec-updates); this file says *how* to decide.
RED_TEAM_CHECKLIST.md lists the runnable checks each prospect lab prints.

## 1. The page's label (decided)
- **Hit** = a season at the mark in **Years 1–3**, 8+ games: WR 14+, RB 15+, TE 12+ at +0.5 per catch, QB 20+ with
  6-point passing TDs. **Starter** = the second mark, same window. The owner decided this Dec 20; it replaces "a
  season ever" for WR / RB / TE.
- **One label function, built before January** (`scripts/predraft/labels.py`, not wired live until the refit). Every
  builder uses it, so the five implementations agree on:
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
| TE variants (hasSS, weight, yard share) | new information | 12+ log loss (27 hits: print the drop-one-player result) | veto only |
| RB ridge vs L2 logistic | same-input swap | 15+ log loss | nothing; **keep the ridge unless the range clears 0** |
| WR garbage-free target shares | new information | MAE + bias gate + squared error | decide, because it is frozen now |
| ESPN in the WR / TE / QB blend | new information | MAE + bias gate + squared error | decide, only if the pregame-snapshot check passes for 2026 too |
| Game-day active odds | new information | log loss (A), then squared error and bias (B) | decide, as one of seven first-look seasons |

## 3. Order
1. **Input fixes on the old labels,** each reported alone (P-04 says this). The RB 15+ ≤ 12+ cap goes in here: no row
   in today's files breaks it, but an edited pick on the page could.
2. **The label switch** with the same model forms. That becomes the new baseline; it is a new target, so P-04's stop
   rule is the check.
3. **Every prospect challenger against that baseline.**
   - Same-position winners are then fit **together**, and the combination is checked.
   - WR EPA is judged against both bases, with and without the breakout form (F2, a February item), because the notes
     say the breakout cutoff trails the model without it walk-forward.
4. **One refit with the winners, then the tier cuts once.**
   - Each tier needs 15+ settled players, and adjacent tiers must be separated, else they merge. Hits fall about 16%
     on the new label, so the 70+ tier shrinks.
   - Then everything that reads the odds (list below).
5. **Weekly challengers:** ESPN first, then active odds.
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
