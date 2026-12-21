# TE Year 2–3 lab: prior, fit strength and start game (filed Dec 21 2026, before any run; January, shadow)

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

## Looks (k = 6, Bonferroni 6; registered in REGISTER.md before scoring)
Each changes one setting from the shipped model, so no grid is searched.
1. **Prior:** `pdl` in place of `lp` (1), at C 0.3 and game 4.
2. **Fit strength:** C = 0.1 and C = 1.0 against 0.3 (2). These are the values R13 names and Stage 2 compared
   (N31).
3. **Start game:** odds from team game 2, 6 or 8 against 4 (3), with games-played ≥ 2 kept.
   - The script's grid stopped at game 12, which isn't a live question: by then most of a rookie season has
     already shown in the Stage 2 inputs.
   - Before game k a TE keeps his pre-draft-based number, as the script does.

If two looks pass, they're fit together once and checked, as JANUARY_PROCESS §3 step 3 does for prospect winners.

## The bar (JANUARY_PROCESS §2)
- **Primary:** held-out log loss on the row-level panel, paired by class.
  - Leave-one-class-out **and** walk-forward must both be lower than the shipped model.
  - Each needs its class-cluster bootstrap range (3,000 draws, 90%, Bonferroni 6) entirely below 0, as the script
    already tests.
- **Wins most classes:** better in more than half the classes, on both reads.
- **Printed, not deciding:** Brier, AUC, and era calibration (classes before 2019 against 2019 on). The TE hit count
  on this label is printed first (the prospect label has 27), and the drop-one-player result is printed too.
- **Non-degenerate:** each look must move at least one row's probability, or it's reported as unreachable, not as
  a pass.
- **Step 0 parity:** the rebuilt baseline reproduces the shipped TE odds (118 of 118, max difference 0.001) before
  any look is scored. The script aborts otherwise.

## If a look passes
It ships in y2_model.py with its NUMBERS row (N22, N25 or the FEAT line). Everything that reads the Year 2–3 odds is
re-checked:
- the Rookies tab;
- the Hold card's Hit read;
- the Weekly Report.

Nothing ships before the owner's call and Fable's checkpoint review.

## Where I'd look hardest for my own error
- **118 TEs and few hits** (the prospect label has 27; this label's count is printed first). Six looks on that is already a lot. A pass driven by two or three players is the
  main risk, which is why drop-one-player is printed.
- **`pdl` for TEs depends on the TE prospect model,** which January may also change (P-04's label switch,
  jan_ideas_lab tests 2 and 7). This lab runs on the post-refit `pdl` if the refit ships first, and says which.
- **Start game and games played interact.** A game-2 start with 2+ games played means rookies who played both games
  only, so the rows differ by look. The comparison is made on rows both versions score, with the count printed.
- **The script's walk-forward comment allows `yr − 1`.** It runs at `yr − 2` as written; `yr − 1` would leak.
