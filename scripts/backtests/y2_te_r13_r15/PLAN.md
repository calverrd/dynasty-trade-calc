# TE Year 2–3 lab: prior and start game (filed Dec 21 2026, revision 1 the same day, before any run; January, shadow)

**Closed Dec 21 2026, not run in this form.** Both looks (the `pdl` prior and the Game 8 start) were scored early at the owner's request, on
`y2_unified/PLAN_jan8.md`'s pooled bar, and neither passed. Fable review 11: no re-runs. Don't run this in January.

**Revision 1** (Fable review 9):
- The lab is down to two looks: the prior and one start game.
- The two fit-strength looks are dropped; N22 is recorded as a convention shared with WR.
- Walk-forward is a direction check, and the range is on the 12 leave-one-out classes.
- The script fixes below are listed.
- The lab runs after the refit, in JANUARY_PROCESS §3's chain.

`run_te_lab.py` was written in Swarm Pass #2 and refers to this PLAN.md, which hadn't been filed. This files it
before any run. **The script's 40-cell grid is not what runs.** It crossed 2 priors × 4 strengths × 5 start games,
which is 39 challengers. That's a grid search on 118 TEs: Bonferroni over 39 leaves almost no power, and a grid
breaks Fable's rule of one form per idea (jan_ideas_lab, rule 2). The script is cut down to the looks below before
it runs, and its stubbed loader (`load_te_panel`, NotImplementedError today) is wired to y2_model.py's TE builder.

## The model under test
Stage 1 of the Year 2–3 model (`scripts/y2/y2_model.py`), TE only: the rookie-season odds by team game.
- Inputs `["lp", "U", "A"]` (FEAT, y2_model.py L64).
  - `lp` = log draft pick. WR moved to `pdl`, our own pre-draft odds, on Dec 7; TE stayed on `lp` (75% of class
    bootstraps on Brier, "not enough").
- C = 0.3 (N22, no comparison on record for TE: rework R13).
- Odds start at team game 4 with 2+ games played (N25, no source: rework R15).
- Label: a 12+ PPG season (TE scoring at 1.5 TEP, 8+ games) in Year 2 or Year 3.
- Stage 2's TE settings (C 0.1, in-season from game 8, y2_stage2.py) are a different model and aren't tested here.

## Window (rule 5)
- TE classes **2013–2024**, 118 TEs (y2_model.py's shipped cohort). 2013 is the first class with snap counts, a data
  limit.
- The 2024 class's Year 3 is 2026, so it settles after Week 18 with `lcs = 2026` (p04 step 2). The lab runs after
  that.
- Walk-forward scores classes 2018–2024, each trained on classes ending two before it (the script's `yr − 2` rule:
  a class's Year 2–3 outcome is two seasons out).
- Every printout stamps classes, TEs, rows and hits.

## Looks (k = 2, Bonferroni 2; registered in REGISTER.md before scoring)
Each changes one setting from the shipped model, so no grid is searched.
1. **Prior:** `pdl` in place of `lp` (1), at C 0.3 and game 4. It's the only look that adds information.
   - In walk-forward, `pdl` must come from a walk-forward prospect fit: a class's pre-draft odds from a model that
     never saw it or any later class.
2. **Start game 8** against 4 (1), with games played ≥ 2 kept. Game 8 is Stage 2's TE start, which gives it a reason.
   - Before game k a TE keeps his pre-draft-based number, as the script does.
   - Games 2, 6, 10 and 12 aren't run: three settings of one dial is a small grid (Fable 9).
- **Dropped, fit strength (R13):** at 118 TEs, C can't be told apart. N22's C 0.3 is recorded as a convention shared
  with WR, and R13 is closed for TE with that note.

If both looks pass, they're fit together once and checked, as JANUARY_PROCESS §3 step 3 does for prospect winners.

## The bar (JANUARY_PROCESS §2)
- **Primary:** held-out log loss on the row-level panel, paired by class, **on the 12 leave-one-out classes**
  (2013–2024). The class-cluster bootstrap range (3,000 draws, 90%, Bonferroni 2) must be entirely below 0, and the
  look must win more than half the classes.
- **Walk-forward is a direction check:** the 7 walk-forward classes (2018–2024) must go the same way (lower log loss),
  with no range.
  - Fable 9: at Bonferroni 6 the walk-forward bar was 0.83%, and 7 of 7 classes agreeing is a 0.78% result, so only
    a clean sweep could pass. The 2028 plan handles its walk-forward read the same way.
- **Printed, not deciding:** Brier, AUC, and era calibration (classes before 2019 against 2019 on). The TE hit count
  on this label is printed first (the prospect label has 27), and the drop-one-player result is printed too.
- **Non-degenerate:** each look must move at least one row's probability, or it's reported as unreachable, not as
  a pass.
- **Step 0 parity:** the rebuilt baseline reproduces the shipped TE odds (118 of 118, max difference 0.001) before
  any look is scored. The script aborts otherwise. Parity is against the **new label**: the Year 2–3 scripts move onto
  `labels.py` (the January label function) before this runs, or parity would check the old label.
- **Which use is graded:** the walk-forward `yr − 2` rule matches the **end-of-season** number. In season, only classes
  through `yr − 3` are settled, so in-season rows are graded walk-forward on `yr − 3`. Both are printed; the
  end-of-season one decides, since it's what the Rookies tab and the Hold card's frozen odds show.

## Script fixes before it runs (Fable 9)
- **`pdl` and `lp` are treated alike before the start game.** Today `lp` gets a fitted prior-only model while `pdl`
  uses the raw pre-draft odds, which are for a different label. Both get the same fitted prior-only model.
- **The panel starts at game 4,** so the dropped game-2 start couldn't have moved a row. That's moot now, and the
  check that each look moves a row stays.
- **The 2+ games rule isn't in the code:** `gp` is loaded and never used. Rows with `gp < 2` get the prior-only
  number, as the shipped model does.
- The 40-cell grid is cut to the two looks above.

## If a look passes
It ships in y2_model.py with its NUMBERS row (N22, N25 or the FEAT line). Everything that reads the Year 2–3 odds is
re-checked:
- the Rookies tab;
- the Hold card's Hit read, and `HH_FIT` is refit if the odds move (§3's chain);
- the Weekly Report;
- Stage 2 (y2_stage2.py), which takes Stage 1's frozen rookie-end odds as an input.

Nothing ships before the owner's call and Fable's checkpoint review.

## Where I'd look hardest for my own error
- **118 TEs and few hits** (the prospect label has 27; this label's count is printed first). Even two looks on that need a clear result. A pass driven by two or three players is the
  main risk, which is why drop-one-player is printed.
- **`pdl` for TEs depends on the TE prospect model,** which January may also change (P-04's label switch,
  jan_ideas_lab tests 2 and 7). This lab runs on the post-refit `pdl` if the refit ships first, and says which.
- **Start game and games played interact.** A game-2 start with 2+ games played means rookies who played both games
  only, so the rows differ by look. The comparison is made on rows both versions score, with the count printed.
- **The script's walk-forward comment allows `yr − 1`.** It runs at `yr − 2` as written; `yr − 1` would leak.
