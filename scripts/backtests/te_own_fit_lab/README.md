# TE weekly model trained on TEs only (Dec 20 2026, lab only)

PLAN.md was filed and pushed before the run. Run from a frame folder:
`python3 run_te_own.py <pl_base.py> <repo> <pbp dir> <sleeper pkl> out`
The frame is from 2013. The Sleeper pkl is the ESPN lab's rows (player_id, season, week, sl), 2022–2025.

**Result: nothing passes, and the live TE recipe stays.**
- The live recipe (TE_SPLIT, every position) reproduces the recorded 3.6961 exactly.
- On the 2018–2021 primary seasons, TEs-only is worse: +0.009 MAE, 0 of 4 seasons, start/sit −1.5 points. That
  matches the README's reason for pooling.
- R2-B's −0.0246 came from the lab recipe without the component split. The split (N128) already holds that gain.
- TE rows weighted 3× improves our TE number (−0.009, 8 of 9 seasons) but not the page at 0.45 (+0.0001). It fails
  rule 5, so it isn't worth a hand-set number.

Outputs: `out/te_own_out.txt`, `out/te_own_rows.csv.gz` (per TE player-week, every variant).

## Where I'd look hardest for my own error
- 2026 Sleeper projections aren't in the Sleeper file, so the blend check stops at 2025 and 2026 start/sit tiers use
  the base projection.
- The 3× weight was tried at one value only, as planned. Other weights weren't tried, so the page result isn't a
  search result.
