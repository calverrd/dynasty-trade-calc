# M as the January challenger: frozen recipe and rules (Dec 21 2026, after Fable's review 11)

Status: **promising, not confirmed.** Nothing live changes.

## What is frozen (the recipe, not the coefficients)
- Code: `lab.py` in this folder (`ours`, `rebuild`, `pick`): the grid of 18 settings, the rungs 0.7 / 0.85 / 1.0 / 1.15, training Games 4, 7, 10, 13 and the last,
  one player's weight per player, and the 50 / 50 average of the two models' log-odds. No input is added or dropped.
- The coefficients are refit on the January data.

## Order in January
1. The games-played rule (settled by the owner Dec 21, JANUARY_PROCESS 1) goes in with the label function, then the prospect refit on Years 1-3, then the current Year 2-3 model on the new odds.
2. **The gate:** M is re-scored once against that refit current model, classes 2011-2023. If its pooled log loss isn't below the current model's, or it isn't better in
   more than half of the 13 classes, it is dropped.
3. **The tripwire:** the 2024 class, once, before it joins any training. Stop if M is worse by more than 0.005 a player. This only vetoes: Fable's
   simulation has it stopping a real gain 8% of the time, a model with no gain 27%, and one that is 0.005 worse 50%.
4. A running tally of M against the current model as the 2024 and 2025 classes finish.

## Wording pinned (it was read after the result the first time)
"Walk-forward the same way" means **the pooled walk-forward difference is below 0**. Its range is printed and doesn't decide. Under that reading Y passed PLAN.md's rule
too; M is chosen over Y on Fable's review and Y's 3 of 8 walk-forward classes, not on the rule.

## Cautions on record (Fable, rechecked here from the saved predictions)
- **The gain is in the older classes:** 2011-2018 -0.0105, 8 of 8; 2019-2023 -0.0011, 2 of 5. In those five Y is worse than the current model (+0.0019) and S best (-0.0058).
  The split was made after seeing the data.
- **Y was shaped by the retest too, not only S.** The retest had shown pre-draft odds plus points per game matching the current model on these classes, and named its
  biggest misses. Y gives WR and TE points per game, and two of its most helped players are on that list. PLAN.md admitted this for S only.
- **Eleven looks today:** M's sign-flip p is 1.3% two-sided, against 0.9% needed if all eleven are one family. Borderline.
- For M: class t-range [-0.0122, -0.0009].
- **The walk-forward isn't fully walk-forward:** early classes' pre-draft odds were fit with later classes, on both sides.

## The games-played rule reaches this model
**Settled Dec 21 (owner): an offensive snap makes a game for WR / RB / TE; a pass attempt or a run for QB.** Both models are refit on it, so M's gate is scored on it.
Today a rookie's games, his points per game and his share of games all count games with a stat line. In 2013-2023, 273 of 574 rookie WR / RB / TE seasons had
at least one more game with an offensive snap (median 2, most 12). Snap counts start in 2012, so the 2011 class keeps the stat-line count under any rule.

## Top band
75%+ said 87%, did 74% (26 of 35; 4.5 misses expected, 9 seen, about 3%). Fable: fix it with wording, by showing the band's record. No shrink look.
