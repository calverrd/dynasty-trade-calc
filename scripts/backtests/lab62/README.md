# Lab 62 — the Auto value adjustment's start and pull (P15) (Dec 13 2026)

**Files:**
- **Plan:** `PLAN.md`, filed 4:56pm CT (commit 5764c75), before any lab code existed.
- **Code:**
  - `l62core.mjs`: the page's grading (`evalValues`, the pick functions), read verbatim from index.html; the Auto
    constants read from the file; the trade-log valuation; the page's fit.
  - **Part A:** `lab62a.mjs` → `lab62a_out.txt`.
  - **Part B (GitHub Actions, `lab-runs.yml`, input `lab62b`):** `fetch_leagues.py` (the crawler's own `get` and
    `trade_row`) and `l62b.mjs`.
  - **Self-tests:** `fetch_selftest.py` (→ `fetch_selftest_out.txt`) and `l62b.mjs --selftest` (→
    `l62b_selftest_out.txt`). They feed in a failed week, leagues flagged as not read in full, and an over-budget run,
    and check each is handled. They also check that every pull changes the score (CLAUDE.md rule 4).
  - **The fetch's time budget:** before any call it checks leagues × weeks ÷ the call rate against 45 minutes (the
    workflow allows 60). At 600 leagues × 15 weeks and 8 calls a second, that's about 19 minutes.
- **Step 0:** `step0_fit.mjs` → `step0a_out.txt`; `lab62a.mjs <Lab 60 inputs> step0b` → `step0b_out.txt`.
- **Inputs (Part A):** the trade log (30,971 trades, Dec 31 2025–Dec 13 2026), ktc-history (Nov 23–Dec 13, 21 days),
  fc-history (Nov 25–Dec 13, 19 days), ktc.json and the FantasyCalc cache of Dec 13. index.html sha faacdb730db12f22
  (stamped in the output). Part A first ran on cb4f2bb977802f35, before comment-only edits to index.html (the NUMBERS
  notes at P15 and N100). The rerun on the committed file gave the same output apart from that stamp. Later
  comment-only edits to index.html (Lab 61's note at the team-type line) change the sha again, not the results
  (rerun Dec 13: identical apart from line 1).

## Step 0 (both passed)
- **(a) The lab against the page itself:** a made-up 12-team superflex TE+0.5 league, through the site checks' hook.
  - **Values:** all 384 players and all 4 next-year generic picks have the same KTC and FantasyCalc values in the lab
    as on the page, and the same top values.
  - **The fit:** the page's `calibrateAdj` and the lab's fit gave the same best strength for KTC and FantasyCalc on 20
    of 20 made-up trade sets. Their best fits ranged from ×0.00 to ×1.40.
- **(b) Lab 60's control:** on Lab 60's inputs (commit 674111d), the lab's value code gives 105 trades at +17.42%,
  Lab 60's number exactly.

## Part A — the start
The page's own measure (the median gap between the sides, over uneven two-team trades), across the market:

| Source (shipped start) | Primary: trade-date values | Sensitivity: last 120 days, Dec 13 values | Whole log (reported only) |
|---|---|---|---|
| KTC (×1.00) | best ×1.75 (95% 1.20–2.30), 933 trades | ×1.15 (1.10–1.30), 6,400 | ×1.15 (1.00–1.20), 9,735 |
| FantasyCalc (×0.15) | ×0.25 (0.20–0.30), 835 | ×0.15 (0.15–0.25), 6,370 | ×0.20 (0.15–0.20), 9,649 |

**Pass rule** (as filed):
- **KTC:** the shipped ×1.00 is outside both intervals. The rule recommends the primary window's best, **×1.75**.
- **FantasyCalc:** the shipped ×0.15 is inside the sensitivity interval: **keep**.
- **The 1.50 cap:** KTC's best is above it in the primary window only, so **keep** the cap.

**Read with it (after looking; not the rule's answer):**
- **The primary curve is flat:** KTC's median gap is 27.1% at ×1.2, 26.5% at ×1.8 and 26.9% at ×2.2. The primary
  window is 3 weeks long.
- **The other windows rule ×1.75 out:** the 120-day window has 7 times the trades and an interval of 1.10–1.30. The
  whole log gives 1.00–1.20.
- **×1.75 would sit above the page's 1.50 cap,** so a league's own trades could only pull Auto down from it.
- **×1.25** is the only value inside both pass-rule windows' intervals, and it's the primary window's best on the
  page's own 0–1.50 grid.
- **The gains are small:** the median gap falls 1.7 points (primary) or 0.3 points (120 days) from ×1.00 to each
  window's best.
- **The owner decides.** No site change has been made.

**Also in the output:**
- **Lab 60's measure:** at no strength up to ×3 is the side taking more pieces even on average (+2–4% at ×3). The
  median measure and the mean measure disagree a lot. A mean is pulled by blowouts; the page's fit uses the median.
- **By format:** most of the primary window's uneven trades are superflex (889 of 933) and TE+ (815). 24+ team
  leagues fit low (KTC ×0.10–0.35 on 18–479 trades), and 8–10 team leagues fit high (×1.00–1.45).
- **Dropped trades:** a trade with an asset that one source doesn't value is dropped for that source and counted. The
  page would borrow the other source's number instead; the lab doesn't.

## Part B — the pull: no test
- **The run:** GitHub Actions, `lab-runs.yml` run #1, input `lab62b`, commit ca26f6d, Dec 13. Output: `l62b_out.txt`.
- **The fetch was clean:** 600 leagues sampled from the crawler's 2,423, weeks 1–14, 8,400 calls, none failed, 7,469
  trades. Step 0 passed: 7,435 of 7,440 fetched trades inside the log's dates are in the log (99.9%).
- **Too few leagues:** only 11 of the 600 had 12+ uneven trades usable by both sources in the last 120 days. The plan
  needs 60, so there's no test and the 25 stays.
- **Why:** the sample averaged about 12 trades a league over the whole season, of every kind; fewer are uneven, and
  fewer still are valued by both sources. At the shipped 25, a league with 5 uneven trades moves 5 / 30 = 17% of the
  way to its own fit. So for most leagues Auto sits near the start, and Part A's start matters more than the pull.
- **Next:** NUMBERS.md R48. It needs a design built for leagues with few trades, with a plan filed first. The plan's
  12-trade minimum isn't lowered after the fact.
- **Audit (Gemini, Dec 13):** no errors found in the run or the write-up.
  - **The retest:** Gemini suggests scoring each league's newest 1–2 uneven trades from its earlier ones, on leagues
    with 4+ or 6+ uneven trades, with the bootstrap by league. Reason: a variance-components estimate is rough here,
    since the page's fit is a median on a bounded 0–1.50 grid and small leagues' fits pile up at the ends.
  - **The start:** Gemini recommends keeping KTC at ×1.00 and FantasyCalc at ×0.15. Most leagues stay near the start,
    and ×1.00 sits inside the whole-log interval (1.00–1.20). The site is unchanged, so that's the status quo.
  - **The owner's decision (Dec 13):** keep KTC ×1.00 and FantasyCalc ×0.15, on Gemini's recommendation. Part A's
    filed rule pointed to ×1.75 (flagged as chosen after looking); the owner took the audit's reading over it.
- **Details set before any run** (the last two from Gemini's review):
  - **Same trades:** a trade must be valued by both sources, so KTC and FantasyCalc score the same trades.
  - **Incomplete leagues:** a league with a week that failed to load is left out (and counted), since its missing
    trades would bend the time split.
  - **The fetch:** it runs on four workers, as the crawler does. The crawler's rate limit is shared across them, so
    the call rate stays at the workflow's 8 a second, and 600 leagues finish well inside the 60-minute limit.
- **Starts:** it also reports KTC at Part A's ×1.75, so the owner can see the pull under either start.

## Part C, Part D
- **Part C:** Blend's start and floor aren't tested (PLAN.md).
- **Part D:** the fit's own numbers are now NUMBERS.md N100 (cap tested here, the rest no source → R47), with comments
  at their lines in index.html.

## Where I'd look hardest for my own error
- **The primary window is 3 weeks:** KTC's interval there is wide and its curve flat, which is what made the rule
  pick ×1.75.
- **The log isn't a random sample of Sleeper:** the crawler finds leagues through the built-in leagues' managers. Its
  recent weeks are mostly superflex TE+ leagues, so the market best is that market's.
- **Fairness:** the lab assumes real trades are fair on average. A lean shared by both sources (stars under-valued,
  say) shows up as a strength.
- **Picks:** valued at mid slot. FantasyCalc is full PPR only, and its picks have no history.
- **Part A's intervals are by trade:** the log has no league ids, so they're narrower than league clustering would
  give. Part B clusters by league.
