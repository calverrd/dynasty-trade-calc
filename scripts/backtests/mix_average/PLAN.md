# Does averaging several fits make the weekly number more accurate? Plan (Dec 29 2026)

Filed with its code before any real error of either challenger was worked out. Lab only: nothing on the site reads this. Builder: Opus 5.6. The checker has not seen it.

**Why.** This week, averaging four fits instead of picking one is what made the Rookies 2.0 odds better (N256). The weekly number's last step is a correction fit once: half a ridge,
half a set of small trees, on what the blend missed. It has never been tried as an average of several fits (searched the plans, READMEs, NUMBERS and NOTES for it). It needs no new
data and could go in with the January refit.

**Baseline: S4** (consensus + team context), as built and live since Dec 28; `proj_dec28/cons.py`'s rows, folds, measures and ranges, imported and run unchanged. It must match
out/cons.txt (-0.1365 against the number before it, 23,144 player-games) or the script stops.

**Two looks, no grid.**
- **A1, redrawn weeks.** S4's correction fit 20 times, each on season-weeks drawn again with replacement from the same training seasons, the 20 corrections averaged. The 20 is
  hand-set (enough to settle an average, small enough to run).
- **A2, three starting points.** The same correction with the same inputs, started from three numbers: the blend with the consensus (S4 itself), the blend without it, and Sleeper's
  number alone. The three finished numbers averaged. A player with no number of ours gets no correction in S4, so he keeps S4's number.

**Window.** Scored on 2022-2025, walk-forward: 4 seasons, 23,144 player-games, QB, RB, WR and TE. Trained on 2018 to the season before. The consensus archive starts in 2020 and S4 needs
training seasons with it, so 2022 is the first season to score. That is a data limit. 2026 Weeks 16-18 are not read.

**Pass rule, each look by itself, all five:**
1. Squared error lower than S4 with the 97.5% range (two looks; the wider of the player and season-week redraws, 3,000 draws) wholly below 0.
2. Lower by at least 0.02 (JANUARY_PROCESS section 14, yardstick 3: less is too small to matter).
3. Lower in at least 3 of 4 seasons.
4. No position shown worse (none has its range wholly above 0).
5. Bias-matched miss and start / sit pairs no worse.

Then 2026 Weeks 1-15, a veto only (used before): vetoed if squared error is higher and pairs are lower. Read only for a look that passes 1-5.
If both pass, the one with the lower squared error goes on. A pass goes to Fable, then into the January refit, never to the site before Week 18 ends.

**Code tests:** a "fit once on the undrawn weeks" version of A1 must equal S4 to the last digit; each look must move rows; `trial` runs everything on invented results (the blend plus
misses dealt out again within position and season) and prints no real error. It runs before the real score.

**My guess before the run:** A1 15%, A2 15%. The correction is already pulled hard toward zero and already averages two kinds of model, so there may be little left to steady.

## Where I'd look hardest for my own error
- The redrawn fits see repeated weeks, so the trees' 200-row floor is a little easier to reach.
- 2022-2025 has been scored many times. A small gain here is worth less than its range says.
