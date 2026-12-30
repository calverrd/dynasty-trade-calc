# Will he still be there? Odds that a player lasts to a later pick

Filed Dec 24 2026, before the first scoring run (CLAUDE.md rule 10: plan, pass rule and code in one commit). The owner, that morning:
"I also like the heat map that shows how likely a player will be there. Not sure if that's doable without adp though."

Question: from a ranked list alone (no ADP), can the Draft Board say how likely each player is to last to each of your picks, and how
much better does it get once this class's real drafts can be read?

## Data (nothing raw goes in the repo)
- **Real drafts:** completed rookie drafts of public Sleeper dynasty leagues, classes 2021-2026, found by walking managers' leagues
  (`crawl.py`; a renewed league's draft, 9 calls a second). Kept as a one-way code, format, date and picks: no names, users or league ids.
  Used: 8+ teams, 3-6 rounds, at least 90% of the picks rookies of that class, not an auction, started after that year's NFL draft ended
  or on its last day.
- **Ranked lists:** archived weekly expert consensus dynasty rookie ranks (1QB) and superflex dynasty ranks cut down to the class,
  Oct 2020 to Aug 8 2025. A draft uses the newest list dated on or before its start, at most 14 days old. Offline testing only.
- 2026 has no archived list, so it can only test the real-draft (ADP) form.

## The model: a race
Every player has an arrival time T with log T = log(x + a) + s * e. x is his place on the list (or his average pick), e a standard draw.
Whoever arrives first is picked first. S_i(t) is the chance he hasn't arrived by t.
- c picks are in: t0 solves "expected arrivals among everyone = c". m more picks are coming: t1 solves "expected arrivals among
  the players still there, given they're still there = m". His odds = S_i(t1) / S_i(t0).
- So a list and two numbers (a, s) give every cell, with no random draws, and it reacts to who's gone: when a favorite slips, the
  players behind him last longer.
- Three shapes of e, one to be picked on the development classes: **G** (Gumbel; each pick is then a weighted lottery among those left),
  **N** (normal), **L** (logistic).
- Players off the list are 30 extra names behind it, so that they can use up picks.

## Rows
Each draft, c in {0, 3, 6, 9, 12, 18, 24, 30} picks made, m in {3, 6, 10, 15, 22} still to come (c + m < the draft's length). Players still there
at c with a list place up to c + m + 18. Outcome: still there after m more picks. Averages are taken within a class, then over classes, so a class
with more drafts doesn't count more. At most 700 drafts a class (random, seed 20261224), for time.

## What it has to beat
- **B0, today's board:** ghost picks (the m best left are gone, everyone else stays), given its best constant for each side from the
  training classes, so it isn't punished for saying 0 and 100.
- **B1, a plain spread:** normal around his list place with one standard deviation in picks (fitted), given he's still there.

## Tests and pass rules (log loss; Brier and calibration beside it)
1. **List only.** Develop on 2021-2024: each class called by a fit on the other three; the shape with the lowest average wins. Then the
   winner, fitted on 2021-2024, runs **once** on 2025. Passes if it beats B0 and B1 in at least 3 of the 4 development classes and in 2025, with the 90% range of the
   2025 gap to B0 (resampling drafts) below zero, and every 10-point calibration bin with 2% or more of the rows is within 8 points
   on the four development classes together.
2. **List made before the NFL draft.** The same shape, with the list as it stood in mid-February, mid-March and mid-April before the draft; (a, s) refitted for each. Reported,
   not pass or fail: it sets how wide the odds are before the NFL draft. No list from December exists, so December uses February's and says so.
3. **Real drafts (ADP).** x = the geometric mean pick in other drafts of the same class and format (superflex / 1QB) that ended before this one
   started, in the last 21 days; not drafted counts as 1.25 x that draft's length. Mixed with the list: place = (n x ADP + k x list) / (n + k) on the log scale, and s^2 slides from
   the list's to the ADP's the same way; k is fitted on 2021-2024. Passes if it beats the list alone in at least 3 of 4 development classes and in 2025.
   2026 (no list): the ADP form with 20+ drafts, fitted on 2021-2025, against **E1**, the plain lookup (the share of past drafts where he
   was there at that pick, given he was there now). Passes if it is no worse than E1 (90% range includes or is below zero).
4. **How many drafts are in by the Sunday after the NFL draft?** A count from the dates, by class. The owner's leagues draft that day.

Known limits, before running: classes share their surprises (every draft of a class sees the same slider), so the honest sample is 5 or 6
classes, not thousands of drafts; the site ranks by market value, not by this consensus list, and no archive of those values exists for
past draft days, so its spread is assumed to be the list's.

**After the first development run (Dec 24, 8:40 a.m.; classes 2021-2024 only, `out/dev_first_run.txt`).** The fit's `a` sat at its starting value in every fold: the
optimizer's default first step from a start of 0 (log of a + 0.5 = 1) is 0.00025. Fixed by giving the first steps; nothing else changed. The run was repeated on the
same four classes (`out/dev.txt`) before 2025 was opened.

## Test 1b: the top of the list (filed Dec 24, 9:00 a.m., after test 1 had passed on 2025, before any run of this form)
Seen after test 1, on the development classes from pick 1 (`top` in lab_mix.py): the list's first player was said to last past pick 1 53% of the time and did
36%; after 12 picks, said 1%, happened 6%. So the form is too unsure at the top and too sure that nobody slides far. The pooled calibration hides it.
- **New shape M:** a logistic that is k times as wide with chance e: usually sharp, now and then way off. Two more numbers (e, k), fitted with a and s.
- **Rows** gain m = 1 and 2, so that the next pick or two counts in the fit. L is refitted on the same rows.
- **Pass rule:** lower log loss than L in all four development classes held out, and the first three places from pick 1 (m = 1, 2, 3, 5, 8, 12) within 10 points on average
  (mean absolute gap, classes alike) and closer than L's. Then once on 2025. It is 2025's second use, so a pass there is weaker evidence than test 1's; it ships only if it beats L there too.
- If it passes, tests 2 and 3 are run again with M (test 2 is only reported; test 3 keeps its rule).

## Test 5: drafts still under way (filed Dec 24, 9:05 a.m., before any run)
Test 4's count: next to no draft has finished by the Sunday after the NFL draft, when the owner's leagues draft, but about one in ten has started. Sleeper shows a live
draft's picks as they're made. Does reading them help on that Sunday?
- **Which drafts are scored:** those that started from noon that Saturday to midnight that Monday, classes 2021-2025. What's in hand for each: other drafts of its class and format
  that had started by then. Sleeper doesn't say when each pick was made, so a draft's picks are spread evenly from its start to its last pick (an assumption: slow drafts
  start fast, so it probably undercounts what would be in hand).
- **Use:** a draft with c picks in says something about a player if he's been taken (log of his pick) or if c is past 1.25 x his place so far (then log of 1.25 x c). Each
  player gets his own n; mixing as in test 3, with test 3's numbers, nothing refitted.
- **Against:** the list alone, and the list with finished drafts only. **Pass rule:** lower log loss than both in at least 4 of 5 classes, and the 90% range of the gap to the
  list alone below zero over all of them. 2025 is in it, so this is not a held-out result for the numbers, only a test of the idea.
