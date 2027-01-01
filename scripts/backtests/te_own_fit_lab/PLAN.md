# TE weekly model trained on TEs only (plan filed Dec 20 2026, before any run)

**Why.** In nearmiss_lab R2-B, a reference line not planned in advance showed that fitting the TE weekly model on TE
rows only cut TE MAE by 0.0246 (2022–2026, lab recipe `pl_base.py`). Today's live TEs train on every position's rows
with position flags (build_proj.py `predict_ppr`, L384–390). An unplanned line can't be adopted, so this plan tests it
properly.

**What's on record against it.** scripts/proj/README.md: "Kept: TEs trained on all positions (start/sit 55.6 →
57.8%)". So pooling was kept for start/sit, not MAE. A TE-only fit has to clear start/sit as well as MAE. No script
or date is recorded for that comparison, and it was made before the TE component split (N128) existed.

## Recipe
- **Base: the live TE recipe.** TE_SPLIT on (N128): receiving points and the rest are fit apart and summed, with the
  component lags F_COMP and the flags isQB / isRB / isWR, trained on every position. Code comes from
  swarm/proj-lab `proj_ablation_lab/run_ablations.py`, whose `C_comp_split` arm is that recipe, exec'd unchanged. A
  first check prints its TE MAE against that lab's recorded C_comp_split number. If they don't match, the run stops.
- **Variants (k = 3):**
  - a) the same split recipe trained on TE rows only, with no position flags;
  - b) TE rows only, without the split (plain PPR, today's F plus F_COMP);
  - c) every position's rows, with TE rows weighted 3× (hand-set middle ground; no source, chosen here so a and c
    bracket the pooling question).
- Ridge + boosting 50/50 with the live settings (alpha 50; depth 4, learning rate 0.04, 300 rounds, leaf 40, L2 5),
  unchanged for every variant.

## Window (CLAUDE.md rule 5)
- Training starts 2013, a data limit: the frame begins with snap counts in 2013. Walk-forward, each season trained on
  all earlier ones.
- **Primary: 2018–2021.** These seasons weren't scored in R2-B, so they're new evidence for this question. 2018 is the
  first season with five earlier seasons to train on.
- **Replication: 2022–2026 (2026 through Week 18 once final).** These seasons produced the lead, so they can only
  replicate it, not prove it.
- **Blend: 2022–2026, the seasons with Sleeper projections.** Scored at the live TE weight 0.45 and at a weight refit
  walk-forward (reported).

## Metrics (canonical scorecard, NOTES section 6 / scorecard.py `grade`)
- MAE, RMSE, bias (projection − actual) and start/sit.
- Start/sit uses pairs inside the TE tier 6–16. Tiers are ranked by Sleeper where Sleeper exists (2022+); in 2018–2021
  they're ranked by the base model's own projection, the same for every variant.
- Week-block bootstrap, 3,000 draws, 90% two-sided, Bonferroni k = 3.

## Pass rule (all must hold, for one variant)
1. Primary MAE: range below 0 and better in at least 3 of 4 seasons.
2. Start/sit not worse than the base by more than 0.5 point on 2018–2026. That's 0.5 of the 2.2-point gain on record
   (hand-set; no source).
3. Bias within ±0.25 PPR of the base's, so it doesn't win by projecting low (the reason absolute-error loss was dropped).
4. Replication 2022–2026: MAE better in at least 3 of 5 seasons.
5. Blend at 0.45: TE MAE range below 0 on 2022–2026.

If more than one variant passes, the simplest wins, in the order a, b, c.

## Self-tests before scoring (rule 4)
- **TE-only purity:** a TE-only training set contains zero non-TE rows.
- **Injection:** planting a +50 PPR WR row in training must leave TE-only predictions unchanged but move pooled ones.
- **Non-degenerate:** each variant's TE predictions differ from the base's on at least 1% of rows by 0.1+ PPR.
- **Leakage:** no lag uses its own week (round 1's checks carry over).

## Knock-on checks if one passes (before any live change)
- TE ranges (ranges.py, qgbm_swap) take the projection as an input, so coverage has to be rechecked.
- The TE blend weight 0.45 was fit on 2025 with the pooled model, so it gets refit.
- Matchups and the D/ST pages don't use TE projections alone; no other caller (grep `predict_ppr` before shipping).

## Where I'd look hardest for my own error
- **Start/sit vs MAE trade.** The README's 2.2-point start/sit gain is the reason pooling exists. A TE-only fit could
  win on MAE by shrinking toward the TE mean and lose on ordering.
- **Thin early training.** 2018 trains on about 4,600 TE rows; boosting with leaf 40 may be underfit there.
- **Variant c's 3× weight is arbitrary.** It's reported against a and b, not tuned.
- **R2-B used the lab recipe, not the live split recipe.** The base check in step 1 is what makes this comparable.
