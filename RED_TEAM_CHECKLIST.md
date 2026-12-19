# Dynasty Rookie Model Adversarial & Red-Team Checklist

## Temporal Leakage & Splits
- [ ] **Enforce strict expanding-window draft-class splits**
  - Train on classes <= T-1, tune on T, hold out T+1; ban random K-fold splits across draft years.
- [ ] **Audit pre-draft vs. post-draft timestamp cutoffs**
  - Strip NFL Draft capital, landing spot, and camp buzz from pre-draft models; verify feature freeze dates.
- [ ] **Apply multi-year horizon embargo buffers**
  - Exclude draft classes without completed N-year outcome windows (e.g., Year 1-3 PPG/WAR) from training labels.

## Target & Sample Bias
- [ ] **Include undrafted and declared non-drafted cohorts**
  - Eliminate survivorship bias by scoring all combine/declared prospects, not just drafted players.
- [ ] **Stress-test injury and opportunity censoring**
  - Compare games-played thresholds vs. per-game efficiency targets so early injuries do not masquerade as busts.
- [ ] **Test multi-threshold binary targets (Top-12, Top-24, Flex)**
  - Verify rank-order stability across hit tiers instead of tuning hyperparameters to a single arbitrary cutoff.

## Feature & Covariate Shift
- [ ] **Run adversarial validation (Train vs. OOT classifier)**
  - Train a classifier to distinguish historical classes from the incoming class; drop features driving AUC > 0.60.
- [ ] **Normalize college era, pace, and conference inflation**
  - Use era-adjusted market shares (Dominator, YPRR, Adjusted Yards/Attempt) rather than raw counting stats.
- [ ] **Inject noise and missingness perturbations**
  - Simulate missing Combine/Pro Day testing and +/- 5% measurement noise; reject brittle high-variance trees.
- [ ] **Ablate draft capital and consensus ADP anchors**
  - Measure standalone prospect signal without draft pick/ADP to ensure the model finds edge beyond market consensus.

## Calibration & Brier/AUC Audit
- [ ] **Decompose Brier Score into Reliability, Resolution, and Uncertainty**
  - Confirm Brier gains come from true probability calibration (Reliability) rather than base-rate shifts.
- [ ] **Evaluate ROC-AUC alongside PR-AUC and Top-Decile Lift**
  - Prevent high overall AUC driven by easy Round 7/UDFA negatives while failing to separate Rounds 1-2 rookies.
- [ ] **Benchmark against naive Draft Capital + Age baseline**
  - Require statistically significant out-of-time Brier Skill Score (BSS > 0) and paired bootstrap AUC gain over baseline.
- [ ] **Audit subgroup calibration by position and draft round**
  - Check reliability curves across RB/WR/TE/QB and Day 1 vs. Day 2-3 picks to catch systematic overconfidence.
