# Lab 62 — the Auto value adjustment's start and pull (P15) (plan, filed Sun Dec 13 2026 4:55pm CT, before any run)

**Why now:** the owner, Dec 13: "Lets work on P15". P15 was excluded from audits by the owner; this lab is his call to
test it. The settings stay his: the lab recommends, the owner decides what ships.

## What the Auto adjustment does (read from index.html before this plan)
- **Start** (`ADJ_PRIOR`): KTC ×1.00, FantasyCalc ×0.15, Blend ×0.50.
- **The league's own fit** (`calibrateAdj`), each set here by hand:
  - **Trades used:** two-team trades from the last 120 days where every asset still has a value. At least 4 are
    needed, at least 1 of them uneven (different piece counts, FAAB not counted). Only the uneven trades are fitted.
  - **The fit:** the strength from 0 to 1.50, in 0.05 steps, that gives the smallest median gap between the sides.
    It's fitted for each source on its own (`bestK`, `bestF`, `bestB`).
- **The pull** (`ADJ_SHRINK_N`): Auto = start + (fit − start) × uneven / (uneven + 25).
- **Blend:** on Auto, Blend grades its KTC half at KTC's Auto and its FantasyCalc half at FantasyCalc's (`evalIds`).
  Blend's own 0.50 start and its floor (0.40, or 0.50 in leagues that start 8 or fewer) grade no trade. Every caller
  was checked: they set the adjustment of the 2-year Hold read when the source is Blend (the trade card's `e2` / `e0`,
  `ideaHold`), and the slider's starting point when switching to manual.

So the KTC and FantasyCalc starts and the 25 decide every Auto grade. They are what this lab tests.

## Part A — the start (here, on the trade log)
**Question:** for a league with no trades of its own, which strength makes real uneven trades look fairest across the
market? That is the right start for each source.

- **Trades:** the trade log (data/trades), filtered exactly as the page's fit filters:
  - two sides, every asset valued (FAAB allowed; it counts nothing), piece counts different without FAAB;
  - picks priced as Lab 60 priced them (page's pick functions, mid slot, 2027–2029 rounds 1–4; a trade with any other
    pick is dropped, since the page values those at 0).
- **Values:**
  - **KTC:** players by the page's format rule (superflex when 2+ QB slots or QB slots × teams ≥ 20; TE+ columns),
    picks from KTC's draft-pick rows through the page's pick functions. Top value = the day's top KTC value in that
    format.
  - **FantasyCalc:** on its own scale, as the page grades it: players from FantasyCalc's 12-team values (superflex or
    1QB, N75), with the page's TE premium (N80); picks from FantasyCalc's pick values through the page's pick
    functions (no KTC conversion). Full-PPR values only, as Lab 60. Top value = the day's top FantasyCalc value.
- **Windows:**
  - **Primary (trade-date values):** KTC from the first day of ktc-history (Nov 23) to Dec 13. FantasyCalc from the
    first day of fc-history (Nov 25) to Dec 13; FantasyCalc picks have no history, so they're priced at Dec 13 values.
  - **Sensitivity (the page's own setup):** the last 120 days (Aug 15–Dec 13) at Dec 13 values. This is what a
    league's own fit sees.
  - **Reported only:** the whole log (Dec 31 2025–Dec 13) at Dec 13 values. It's the 2026 season, every trade the
    data has (house rule 5). Old trades priced at today's values mix value changes into the gap, so it isn't in the
    pass rule.
- **Grid:** 0 to 3.00 in 0.05 steps. The page's fit stops at 1.50; the wider grid shows whether that cap binds.
- **Objective:** the page's own, the median gap (%) over the uneven trades. A tie goes to the smaller strength, as on
  the page.
  - **Also reported:** the strength at which the side taking more pieces comes out even on average. That's Lab 60's
    control measure, a mean signed gap of 0.
- **Interval:** 2,000 bootstrap resamples by trade (the log has no league ids). The best strength is found again in
  each resample; the interval is the 2.5th to 97.5th percentile.
- **By format (reported, not decided):** team count (10, 12, 14, 16, 24+), superflex / 1QB, and TE+. The page has one
  start per source; a start by format would be a new feature, for the owner.
- **Step 0** (no match, no test):
  - **(a) The fit:** the lab's objective code gives the same best fits as the page's own `calibrateAdj` (run through
    the site checks' hook on the made-up league in tests/site/fixture.mjs, on a made-up trade set), to the 0.05 step.
  - **(b) The values:** on Lab 60's inputs (commit 674111d), the lab reproduces Lab 60's control: +17.42% on 105
    player-only trades.
- **Pass rule (the recommendation to the owner):**
  - A source's start changes only if the shipped start (KTC 1.00, FC 0.15) lies outside the 95% interval of the
    market's best strength in both windows.
  - The recommended start is then the primary window's best strength.
  - If the best strength is 1.50 or above in both windows, the lab also recommends raising the page's 1.50 cap, to
    the top of the primary interval rounded up to 0.05 (3.00 at most).
  - Otherwise: keep.

## Part B — the pull (GitHub Actions)
**Question:** how far should a league's own trades move it from the start? 25 means 25 uneven trades move it halfway.
This needs trades grouped by league, and the public log has no league ids (on purpose). So it runs in Actions, where
the trade crawler's league list lives (the Actions cache). It prints pooled numbers only.

- **Leagues:** a fixed-seed (62) random sample of up to 600 current-season leagues from the crawler's list. The cache
  is restored read-only; nothing is saved or committed.
- **Trades:** each league's trades from Sleeper's transactions, parsed with the crawler's own `trade_row`, kept in
  the runner's memory and temp files only. Valued at Dec 13 values, as the page's fit values them, with the Part A
  code.
- **Per league:**
  - **The set:** the page's fit set over the last 120 days. Leagues need 12+ uneven trades.
  - **The split:** by time. The older half is "the trades so far"; the newer half is the test.
- **Each pull:** N = 0 (the league fit alone), 5, 10, 25, 50, 100, 200, and ∞ (the start alone).
  - **The Auto strength** = start + (the older half's fit − start) × u / (u + N), with u = the older half's uneven
    count. The fit is the page's (0–1.50 grid).
  - **Score:** the newer half's median gap at that strength. Each league scores once; the pooled score is the mean
    over leagues.
  - **Sources:** KTC and FantasyCalc, each at its shipped start. Part A's recommended start, if it differs, is also
    reported, as is a 0–3.00 grid if Part A recommends a wider cap.
- **Interval:** 2,000 bootstrap resamples by league, of each N's difference from N = 25.
- **Pass rule:**
  - 25 changes only if one N beats 25 on the mean of the two sources, with the difference's 95% interval below 0 for
    KTC and for FantasyCalc.
  - Fewer than 60 leagues with 12+ uneven trades means no test.
- **Step 0:**
  - **The code:** a self-test on made-up leagues (the site checks' fixture players) runs the code end to end.
  - **The parse:** in Actions, at least 95% of the sampled leagues' trades in the log's months must also be in the
    log (matched by the crawler's one-way code). That shows the parse is the crawler's.

## Part C — Blend's start and floor (not tested)
They grade no trade on Auto, so the trade log can't test them. They do set the 2-year Hold read's adjustment when the
source is Blend. The Hold read was graded on the 2020–2025 backtest at the adjustment of the time, so a change belongs
with that read's own test (R43), not here. The How it works line saying they "apply only when you set Blend's
adjustment by hand" leaves out the Hold read. A wording fix goes to the owner; no number changes.

## Part D — documentation (house rule 6)
The fit's own hand-set numbers get NUMBERS.md rows in the same commit as the results: the 120 days, the 4 trades, the
1 uneven trade, the 0–1.50 grid and its 0.05 step, and the median. Each gets a source where one is on record, or "no
source" and a rework entry. This lab tests the cap (Part A) and nothing else among them.

## Where I'd look hardest (stated before running)
- **Fairness:** real trades aren't fair one by one. The lab assumes they are on average. A market-wide lean (stars
  under-valued by both sources, say) would show up as a strength, not as a value error.
- **Old trades at today's values:** the sensitivity window prices 4-month-old trades at Dec 13 values. Players who
  rose since then make the side that got them look ahead.
- **Picks at mid slot,** FantasyCalc full PPR only, and FantasyCalc picks without history.
- **No league clusters in Part A:** the interval is by trade and narrower than league clustering would give.
- **Part B's time split:** a league's later trades can differ from its earlier ones (deadline deals). The split is
  the same for every N, so it can't favour one.
