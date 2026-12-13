# Lab 60 — what real trades say picks are worth (Dec 13 2026)

**Files:**
- **Plan:** `PLAN.md`, filed 2:04pm CT, commit f5eca83, before any run.
- **Runner and output:** `lab60.mjs` → `lab60_out.txt`.
- **Control:** `control.mjs` → `control_out.txt`. Added after looking at Part A (labelled below).
- **Inputs:**
  - `fc_scale_sf.json` / `fc_scale_1qb.json`: the page's own FantasyCalc-to-KTC conversion, sampled at 0–12,000
    through the site checks' hook on made-up 12-team leagues.
  - The trade log (data/trades: 30,971 trades).
  - ktc-history.json, ktc.json and the FantasyCalc cache of Dec 13.
- **Code:** the page's pick functions and `evalValues` are read verbatim from index.html.

## Deviations from the plan (stated, not hidden)
- **Clustering, corrected:** the first run (2:05pm) keyed the trade clusters on a hash of each trade id's first 6
  characters, which can put two trades in one cluster by chance. `lab60.mjs` now makes each trade its own cluster
  explicitly, and `lab60_out.txt` is that run on the same inputs. Every point estimate and the primary window are
  identical; the Sep–Dec intervals moved in the third decimal. The decision doesn't change.
- **On today's later files:** `lab60_rerun_current_inputs.txt` is the same code on Dec 13's later KTC files, after a
  fix gave six more players Sleeper ids. Part A has 525 trades and Part B 286; S2 is again the only scheme inside
  both intervals (×1.17 primary, ×1.03 Sep–Dec). The control on those files: the side taking more pieces is +17.0%
  ahead (109 player-only trades).
- **No league clustering:** the plan said Part B resamples leagues. The trade log holds no league ids (on purpose:
  they're private), so `lab60.mjs`'s "league" key is a hash of the trade id: every trade is its own cluster. The
  intervals are therefore by trade, and narrower than league clustering would give.
- **The control is new:** `control.mjs` wasn't in the plan. It was added after Part A's result looked too large to be
  about late picks alone.

## Part A — 12-team leagues, 3rd/4th-round picks (Nov 23–Dec 13, trade-date KTC; 519 usable trades)

| Pick price | Mean gap, pick receiver's side | Implied multiplier on its 3rd/4th prices |
|---|---|---|
| K: KTC | +11.2% (8.6 to 13.9) | 0.825 (0.779 to 0.872) |
| B: site Blend | +12.8% (10.1 to 15.5) | 0.815 (0.767 to 0.858) |
| F: FantasyCalc on KTC's scale | +14.0% (11.3 to 16.5) | 0.804 (0.767 to 0.836) |

**The control** (added after looking):
- **1st- and 2nd-round receivers:** they lean the same way (+16.7% and +13.6% under KTC prices).
- **Player-only trades:** the side taking more pieces is +17.4% ahead even after KTC's full value adjustment (+32.4%
  raw).
- **What that means:** pick receivers usually take more pieces, and real managers pay more to consolidate than KTC's
  formula credits. So Part A's lean is mostly piece count, not late-pick price. It can't be split from the pick price
  with this design.

**Pass rule:** not met. K's own interval sits above 0, so this is "anything else": reported, **no change**.
- **The consolidation finding:** it's about the value adjustment's strength. That's the owner's setting (P15, excluded
  from audits): reported to him, not acted on.

## Part B — 24- and 32-team leagues, any pick

| Scheme | Primary: Nov 23–Dec 13, trade-date KTC (27 usable trades) | Sensitivity: Sep 1–Dec 13, today's values (278) |
|---|---|---|
| S0 site today (decay ×0.6, N82 discount) | mean −23.2%, implied ×1.441 (1.167 to 1.828) | −15.8%, ×1.353 (1.241 to 1.477) |
| S1 sources' step ×0.83, with N82 | −19.5%, ×1.365 (1.078 to 1.623) | −11.4%, ×1.237 (1.120 to 1.339) |
| S2 sources' step ×0.83, no discount | −9.1%, ×1.170 (0.908 to 1.350) | −1.9%, ×1.036 (0.953 to 1.120) |

**Reading:**
- **The site underpriced deep picks:** after today's FantasyCalc fix, deep picks in 24/32-team leagues were priced
  too low. Pick receivers come out behind.
- **The direction is safe from the confound:** pick receivers take more pieces 271 times to 35 since Sep 1, so the
  consolidation effect from Part A pushes them to look ahead, yet they still come out behind.
- **Why the discount went wrong:** N82 was fitted to 5 trades while FantasyCalc's half inflated these picks (up to
  6× KTC), so it partly offset that bug.

**Pass rule:** S0's interval excludes 1, so the deep-pick pricing changes. S2 is the only scheme whose interval
contains 1 (both windows), so S2 is adopted:
- **Decay:** past the priced rounds, ×0.83 a round (was ×0.6). NUMBERS.md N81.
- **Discount:** the 24+ team pick discount is retired. N82.
- **The minimum:** the primary window has 27 usable trades, just over the 25 the plan requires.

**Effect** (made-up 24-team 1QB league, Blend):
- **Round 1:** 1.01 6,238 → 6,930.
- **The round boundary:** 2.24 1,576 → 1,970; 3.01 837 → 1,653. The old 47% drop across that boundary is now 16%.
- **Deep picks:** 4.24 156 → 815; 2028 4th 163 → 900.
- **Unchanged:** 12-team leagues (0 of 72 picks; 0 of 86 in a 5-round league). Their picks are all inside the priced
  rounds.

## Where I'd look hardest for my own error
- **Part B's primary window is small:** 27 trades. The sensitivity window has 278 but uses today's values for trades up
  to 3 months old. Both point the same way, and S2 is the only scheme inside both intervals.
- **Picks have no slot in the log:** each is valued at its round's mid slot. Next-year picks of bad teams are worth
  more than that, and good teams' less. That's noise, not bias, unless pick receivers skew to one kind.
- **Formats:** only full-PPR FantasyCalc picks are used, and TE+ isn't applied to FantasyCalc's half of picks. That's
  small, since picks don't carry the TE premium.
- **The consolidation effect:** it inflates every pick receiver's score equally across schemes, so it can't flip
  Part B's choice. It can make S2 still slightly low, which the sensitivity window's ×1.04 suggests is small.
