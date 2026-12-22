# Rookies 2.0: the receiver model at every position

Filed Dec 22 2026, 7:17 am Chicago, before any RB, TE or QB class of 2011–2023 was scored with it. Side project. Nothing on the January list moves: the frozen Year 2–3 challenger isn't
rerun, the 2024 class stays shut, and 2025–2026 aren't scored.

**Owner, Dec 22:** "We are going to put these new rookie models on the website as a Nesta tab under the current rookies page. We will call our rookies 2.0 beta." And: "I want the model based on B2S, but I
also like to include a career hit rate to add more context to a player and their career."

## The model
The receiver model of ../wr_rookie_b2s (its plan, test and red team are there), **unchanged**. Nothing is chosen or tuned on RB, TE or QB. Only the facts of a position differ:

| | Hit | Points | A season counts | Shown as a rookie |
|---|---|---|---|---|
| WR, RB | B2S 14+ | PPR | 7+ games, weeks 1–17 | points per healthy game |
| TE | B2S 12+ | PPR, 1.5 a catch | 7+ games, weeks 1–17 | points per healthy game |
| QB | best single season of Years 1–3, 20+ | 6-point passing touchdowns | 8+ games | points per game played |

QB is per game played because a rookie who sits behind a starter isn't being judged. On 1999–2010 the two ways score about the same everywhere (dev.txt).
Draft-day odds are the Prospects 2.0 Beta tab's, held out twice, as in the receiver test.

## Graded against, classes 2011–2023, rookies with 2+ games, each class held out
- **R, the live rookie page's model converted to the same target:** its own inputs, shape and strength at each position (TE from 2013, where its snap counts start).
- **The fair rival (Fable's point on the receiver test):** a plain logistic on draft-day odds, points a game, and Year 1 as the target counts it. R never sees Year 1's points at WR and TE, so beating R alone doesn't show the form is better.
- Draft-day odds alone.

## Rule, one test a position (k = 3; the receivers' test is already in)
Log loss at the hit mark, season end, new minus R:
- **Better:** lower, its 90% range (classes redrawn) below 0, better in more than half the classes, and lower on average over Games 4–15 and season end.
- **Leaning better:** lower in both, with the range through 0. Anything else is level or worse.
- Any claim also states the result against the fair rival.

**What the tab shows:** the new model where it is better or leaning better, otherwise R. Either way the tab says which, and how it did.

## Beside the B2S odds
- **The next two years alone** (Years 2 and 3 averaged; QB: the better of the two), from the same paths.
- **His career number:** the chance of a hit season (8+ games) at any point. It is the chance he has done it by the end of Year 3, from the same paths, plus the chance that someone who hasn't does it later: a
  logistic on draft-day odds and points shown, fit on players of classes 2011–2020 who hadn't hit by Year 3 (later classes haven't had the time). Checked on classes 2011–2020. Shown only if what it said adds up to
  within 20% of the players who did it.

## The locked file
The 2024–2026 rookies' odds are locked when the tab is built, **for the record only**: whatever they show, no model changes because of it (Fable's caution on the receiver file, which this note covers too).

## Where I'd look hardest
1. QB: 30 hits, and Year 1 can settle the answer alone. A good score there may be mostly that.
2. TE: 14 hits, 11 classes for R.
3. The career number leans on classes whose careers are still going.

## Amendment 1 (Dec 22, 7:19 am Chicago): the career number
The four tests ran once and stand. The career number as filed failed its own check: on classes 2011–2020 it said 45 receivers and 20 tight ends would have a hit season, and 58 and 26 did (RB 48 against 50, QB 30
against 33). The owner asked for the number, so it's made a plainer way instead: an ordinary logistic on draft-day odds and points shown, fit on classes 2011–2020 with the graded class out, or 100% once a finished
rookie year was already a hit. Same check. It is context beside the B2S odds, no verdict uses it, and the tab never shows it below them (two seasons averaging the mark means at least one reached it).

## Amendment 2 (Dec 22, 8:43 am Chicago): QB shows the live model
Made after the results were in, so it is the owner's call and not the filed rule's. He made it on Fable's review of the graded run. The verdicts and the scorecard stand as graded.
- **Why:** a 20+ rookie season is already the QB hit. For those quarterbacks nothing is left to predict: the new model says 100% and the live one, a logistic, said 54% to 96%.
- **What changes:** the comparison that picks the model for the tab counts only rookies whose answer is still open at season end. At WR, RB and TE that is everyone, because B2S needs a second season. At QB it leaves out 11 of 84,
  and on the other 73 the new model is behind (error 0.4424 against 0.4240, +0.0184 [90% -0.0423, +0.0779]; after_review.txt).
- **So QB shows the live model, converted,** and a finished 20+ rookie year is marked as done.
- **TE stays on the new model** (the owner's answer the same morning): its lead isn't proven, and none of it comes from settled players.

## Amendment 3 (Dec 22, 1:35 pm Chicago): the career number during a season
Filed with its code (`career.py`, `career_test.py`) before the new number is scored on any class of 2011–2023. The owner asked for it ("correct it and then push").
- **What's wrong.** Amendment 1's number is one logistic on draft-day odds and points shown. It doesn't know that a season is about to end as a hit, and a rookie season at the mark is a career hit already.
- **What I had seen, on 2011–2020, before writing this:** rookies at the mark with 6+ games played. After team games 14 and 15 it said 84% and all 44 did it; after 12 and 13, 84% and 99%; after 8 to 11, 85% and 95%. Below the mark it was about right (26% to 29%, against 27% to 32%).
- **The new number:** the chance this season becomes a hit, plus the chance it doesn't times the chance a later one does.
  - *This season:* the points he has are known; only the team games left are open. Does he play each one: a logistic on whether he played the last one and the share he has played, on every rookie game of the other classes. How many points: his average, pulled toward his draft-day odds as in the
    model, with a spread that grows with it. Nothing in it is set by hand: every rate comes from the other classes.
  - *A later one:* Amendment 1's logistic, fit on classes 2011–2020 whose rookie year wasn't a hit.
  - After the season it is Amendment 1's number exactly, so no past class's career line on the page changes.
- **Worked out on classes 1999–2010** (one form, no choice between versions; draft slot stands in for draft-day odds there): error 0.3391 to 0.3379, better in 5 of 12 classes. Where it said 90% or more that this season would be a hit, it said 98% and 96% did; at 75–90%, 84% and 82%.
  A game's spread per point of average is about the same from 3 points a game to 20, which the form needs.

**Rule, one test, each class held out, team games 4–15:**
1. All positions together, classes 2011–2020, every rookie counting once: its error is lower than Amendment 1's.
2. At every position what it says adds up to within 20% of the players who did it (Amendment 1's check).
3. Rookies at the mark with 6+ games played, after team games 12–15: what it says is within 10 points of what happened.
4. The part for this season alone, classes 2011–2023: where it says 90% or more, at least 85% did; where it says under 10%, at most 10% did.

If all four hold, the page shows it. Otherwise Amendment 1's number stays and the README says where it runs low. The B2S odds, tiers and verdicts don't use it, so they can't move.
