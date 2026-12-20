# Prospect lab red-team checklist (rewritten Dec 20 2026 after Fable's second review)

Every line is a check the lab prints, with a threshold. The old 14 generic boxes are gone: several contradicted the
repo (stripping draft capital, adding undrafted players, train / tune / hold-out splits, "reject trees"). The bar
and order are in JANUARY_PROCESS.md. "To build" marks a helper that doesn't exist yet; it is written before January.

## Before the run
- [ ] **Reproduce the shipped file to the digit.** The lab's incumbent fit reproduces `data/predraft-<pos>.json`'s
  settled odds within 0.05 points on every row. Command: the lab prints the largest gap and stops above 0.05.
- [ ] **Hash every input file:** dataset CSV, frames, usage files, stats. The SHA-256s are printed at the top of the output.
- [ ] **The settled-class rule:** classes ≤ (last final season − 2), from the one "season final" function
  (JANUARY_PROCESS §1). The lab prints the class range and count.
- [ ] **The register:** the variant is added to `scripts/backtests/REGISTER.md` before it is scored.

## Scoring (printed for every variant)
- [ ] **Against the incumbent,** leave one class out: primary metric Δ, Bonferroni range, classes won. Against
  pick-only only as context.
- [ ] **Exact sign-flip test** on the class means, beside the bootstrap range. The 13-class bootstrap's nominal 90%
  covers about 85%.
- [ ] **Most influential:** the result without its most influential player and without its most influential class.
  One hit at 2% odds costs 3.9 log-loss units; a 0.003 gain across 411 WRs totals 1.2. A pass that flips sign when
  one player is dropped is reported as fragile and isn't adopted on that lab alone.
- [ ] **Inside Rounds 1–3:** the metric and AUC for picks 1–105 only, since pooled AUC (0.86–0.91) hides 0.65–0.74 there.
- [ ] **Predicted vs actual hits by class:** sum of odds vs hits, each class, and the largest miss.
- [ ] **Calibration by draft round** (1, 2, 3, Day 3): shown vs actual hit rate with n.
- [ ] **Games-gate stress:** the result with a 6-game and a 10-game gate beside the 8-game label. A pass that
  disappears at one of them is reported.
- [ ] **Pick-only benchmark:** printed as context, not as the bar.

## After adoption
- [ ] **Post-draft snapshot:** when a class turns "final" after the draft, its odds are saved (the numbers used in
  rookie drafts). Extends `snapshot_predraft.py` (to build).
- [ ] **Removal rule:** the input is re-scored on each newly settled class and removed after two against it.
