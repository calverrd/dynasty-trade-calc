# WR rookie model on B2S: the plan

Filed Dec 22 2026, before any 2011–2023 class was scored in this folder. Side project, lab only.

**Owner (Dec 22):** "The goal of the rookie models is to take their rookie season production and use them to project how likely they are to be successful in
their future two years. It gets graded on b2s as well. Take a look at our notes for ideas."

**Clear of the January list.** Nothing in JANUARY_PROCESS moves. The frozen Year 2–3 challenger (y2_unified, M) isn't rerun, its gate and its 2024 check stay unused,
and the 2024–2026 classes aren't scored. build.py leaves the 2024 class's Years 2 and 3 blank.

## Target
- **B2S 14+**: his best two seasons of Years 1–3, averaged (7+ games, weeks 1–17, a shorter season = 0). This follows the owner's Dec 18 plan
  (b2s_migration/PLAN.md, scope 2): after a rookie year, Year 1 is an input and B2S still covers Years 1–3.
- Printed beside it, never used to choose: Years 2 and 3 averaged at 14+, and the live rookie model's own target (best single season of Years 2–3 at 14+, 8+ games).

## The model (picked on the 1999–2010 classes only: dev.txt, dev_games.txt)
B2S worked out from its own definition, not guessed as a yes or no. `forms.in_season()`, no options changed:
1. **What he has shown:** points per healthy game. Games missed hurt are left out. Games he was available for and didn't play count as zero. The number is pulled toward what
   his draft-day odds say, by about as many games as the data asks for (2 on the older classes).
2. **Year 1** is known at season end. Before then, how it finishes is a spread of outcomes.
3. **Year 2, then Year 3,** each a spread of outcomes: does he play 7+ games, and at what points a game. The spread is how far past receivers finished from the same projection.
4. The best two of the three are averaged on every path. His odds are the share of paths at 14+. Every mark from 10 to 20 comes from the same paths.

Inputs: his draft-day B2S odds (the live WR prospect model retrained on B2S, as on the Prospects 2.0 Beta tab), his rookie games so far, and why he missed the ones he missed.
Draft-day odds are fully held out: when class A is graded, class B's odds come from a fit without A or B.

## Looks (k = 3)
1. **A**, the model above. This is the test.
2. A with his usage per healthy game (the live model's weights) as one more input.
3. The average of A and the converted live model, in log-odds.

## Graded against
- **R, the live rookie model converted to B2S:** its inputs (pre-draft odds, usage per team game, share of games), shape and strength, retrained on B2S with the same draft-day odds.
- The live odds as they are, by order only (they aim at another target).
- Draft-day odds alone; rookie points a game alone; the two together.

## Rule (classes 2011–2023, each graded by a fit that never saw it)
Rookies with 2+ games, the ones the live model scores. A log loss at 14+ against R's:
- **Better:** lower at season end, its 90% range (whole classes redrawn) below 0, better in 7+ of 13 classes, and lower on average over Games 4–16.
- **Leaning better:** lower in both, with the range through 0. Anything else is level or worse.
- Looks 2 and 3 replace A only if their 95% range against A is below 0.
- The ladder (ranked probability score, 10 to 20) is printed for all. If it disagrees with the rule, the report says so first.

Also printed: AUC; hits among the same number of top names; the live page's four tiers (50 / 25 / 10); said against did; three eras; every rookie drafted, not only those with 2+ games; and the same
form aimed at the live model's own target, with the live model's own pre-draft odds, against the live odds.

## After the grade
Nothing ships. The 2024–2026 rookies' odds go in a locked file with its hash, to be graded only after the January list's own tests are done.

## Known going in
- The notes had already shown on these same classes that pre-draft odds plus rookie points do as well as the live model (y2_retest), that damped usage helps receivers (NOTES, Nov 26–27),
  and that a fit on points beats a fit on yes or no (y2_stage2/y2lab/ev2.txt). They pointed me here, so 2011–2023 isn't untouched ground for the idea. The form and its settings weren't chosen on it.
- The older classes have 23 hits, no college file before 2005 and no targets from 2000 to 2008. They ran on draft slot and points alone.
- Rosters list a player's own status by week only from 2016. Before that a missing row is read as hurt for rounds 1–3 (build.py).

## Where I'd look hardest for my own error
1. Hurt against benched, before 2016.
2. Year 1 is part of B2S, so any model that sees it looks sharp. That's why R sees it too, and why Years 2 and 3 are also graded alone.
3. The spread's leftovers must come from the training classes only.
