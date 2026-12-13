# Lab 60 — what real trades say picks are worth (Dec 13 2026)

**Files:**
- **Plan:** `PLAN.md`, filed 2:04pm CT, commit f5eca83, before any run.
- **Runner and output:** `lab60.mjs` → `lab60_out.txt`.
- **Control:** `control.mjs` → `control_out.txt`. Added after looking at Part A (labelled below).
- **Review checks:** `review_checks.mjs` → `review_checks_out.txt`. Added after looking, from Gemini's review of Dec 13
  (section below). Run on the inputs at commit 674111d, the same files `lab60_out.txt` used.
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
  they're private), so `lab60.mjs`'s "league" key is each trade's own id: every trade is its own cluster. The
  intervals are therefore by trade, and narrower than league clustering would give.
- **Resamples, not logged at the time:** the plan said 2,000 resamples. `lab60.mjs`'s implied-multiplier intervals
  (`impliedCI`) used 300; the gap intervals (`ci`) used 2,000. Gemini's review found it. `review_checks.mjs` reruns the
  implied-multiplier intervals at 2,000, with the same code and inputs:
  - **Primary:** S0 ×1.441 (1.122 to 1.806), S1 ×1.365 (1.104 to 1.614), S2 ×1.170 (0.934 to 1.362).
  - **Sep–Dec:** S0 ×1.353 (1.226 to 1.481), S1 ×1.237 (1.134 to 1.344), S2 ×1.036 (0.952 to 1.118).
  - **The decision doesn't change:** S2 is still the only scheme whose interval contains 1, in both windows. The
    Part B table below keeps `lab60_out.txt`'s 300-resample intervals as the record of what ran.
  - **To make the 2,000-resample run finish:** `review_checks.mjs` caches `pickPrice`'s answers (the function rebuilt
    the FantasyCalc pick table on every call). The cache is exact: the primary intervals came out the same, digit for
    digit, with and without it.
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
contains 1 (both windows; also at the plan's 2,000 resamples, see Deviations), so S2 is adopted:
- **Decay:** past the priced rounds, ×0.83 a round (was ×0.6). NUMBERS.md N81.
- **Discount:** the 24+ team pick discount is retired. N82.
- **The minimum:** the primary window has 27 usable trades, just over the 25 the plan requires.

**Effect** (made-up 24-team 1QB league, Blend):
- **Round 1:** 1.01 6,238 → 6,930.
- **The round boundary:** 2.24 1,576 → 1,970; 3.01 837 → 1,653. The old 47% drop across that boundary is now 16%.
- **Deep picks:** 4.24 156 → 815; 2028 4th 163 → 900.
- **Unchanged:** 12-team leagues (0 of 72 picks; 0 of 86 in a 5-round league). Their picks are all inside the priced
  rounds.

## Review checks (added after looking: Gemini's review, Dec 13)
None of these were in the plan, and none changes what shipped. Point estimates unless stated; `review_checks_out.txt`.
A negative gap means the site still prices the pick receiver's side below what the trade gave up.

- **Same number of pieces on each side** (no consolidation pull): S2's gap is −31.2% (10 trades, primary) and −7.5%
  (76, Sep–Dec); S0's is −45.3% / −23.7%. Pick receivers still come out behind without the piece-count confound, and
  S2 is closest. Gemini had −7.65% on 75 trades; its piece count differs by one trade. Same reading.
- **24- vs 32-team leagues, Sep–Dec:** S2 +0.8% (60 trades) and −2.6% (218). The primary window has 5 and 22 trades
  (+15.6% / −14.7%): too few to split. Matches Gemini.
- **Value adjustment at half strength (k 0.5):** S2 is still the scheme closest to ×1 (×1.036 primary, ×0.906 Sep–Dec;
  S0 ×1.326 / ×1.218). Same choice. Matches Gemini.
- **Split by picks past the priced rounds** (the only picks the decay change touches):

  | Implied multiplier | Primary: with one (14) | Primary: without (13) | Sep–Dec: with one (173) | Sep–Dec: without (105) |
  |---|---|---|---|---|
  | S0 (×0.6, discount) | ×1.663 | ×1.237 | ×1.729 | ×1.048 |
  | S1 (×0.83, discount) | ×1.494 | ×1.237 | ×1.413 | ×1.048 |
  | S2 (×0.83, no discount) | ×1.271 | ×1.064 | ×1.138 | ×0.907 |

  - **The decay change is supported** in both windows. Picks past the priced rounds may still be priced low under S2
    (×1.14 to ×1.27 to balance).
  - **Retiring the discount is mixed.** On trades with no deep pick, only the discount differs (S0 = S1 there). It
    moves the multiplier closer to 1 in the primary window (13 trades), but overshoots in Sep–Dec (105 trades: ×0.907
    without it, ×1.048 with it). Gemini read this split as supporting both parts of S2; the discount part is less clear
    than that.
  - **Not acted on:** the split was chosen after looking, and the plan's rule decided on all of Part B. Both points go
    on the rework list (NUMBERS.md R46) for a planned retest.
- **Consolidation in 24/32-team leagues** (`control.mjs`'s check: player-only trades, the side taking more pieces,
  on Dec 13 values): −7.0% after KTC's full adjustment, +16.0% raw (17 trades, Sep–Dec); +6.9% / +24.6% on the whole
  log (47 trades, Dec 31 2025–Dec 13). The primary window has 1 trade. Gemini's +6.94% was the whole log and its
  −6.97% the Sep–Dec window: both match. Either way it's far smaller than the 12-team +17.4%, on too few trades to
  read.
- **The round boundary:** 2.24 → 3.01 now drops 16% (1,970 → 1,653) and the curve still falls pick by pick. Gemini had
  about 15%. No change.

## Where I'd look hardest for my own error
- **Part B's primary window is small:** 27 trades. The sensitivity window has 278 but uses today's values for trades up
  to 3 months old. Both point the same way, and S2 is the only scheme inside both intervals.
- **Picks have no slot in the log:** each is valued at its round's mid slot. Next-year picks of bad teams are worth
  more than that, and good teams' less. That's noise, not bias, unless pick receivers skew to one kind.
- **Formats:** only full-PPR FantasyCalc picks are used, and TE+ isn't applied to FantasyCalc's half of picks. That's
  small, since picks don't carry the TE premium.
- **The consolidation effect:** it inflates every pick receiver's score equally across schemes, so it can't flip
  Part B's choice. It can make S2 still slightly low, which the sensitivity window's ×1.04 suggests is small.
- **S2 isn't right everywhere:** the review split (after looking) says picks past the priced rounds may still be low
  (×1.14 to ×1.27), and picks inside them may now be a little high in Sep–Dec (×0.91). Those two errors offset in the
  pooled ×1.04. R46 retests both with a plan.
