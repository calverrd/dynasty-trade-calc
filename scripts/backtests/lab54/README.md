# Lab 54: QB Year 2-3 odds with recency-blended PPG (Dec 12 2026)

Plan filed first: `lab54_plan_qb_recency_ppg.txt` (12:45pm Central, sha256 28d224fd564f3879). Spec: Gemini's Q10 from its
Year 2-3 workshop. Run: `FRAME_OUT=frame54.csv python3 l54_frame.py <nflverse cache> <dir>/rookie-y2.json` (predraft-*.json
beside the output), then `python3 l54.py frame54.csv <repo>/data/rookie-y2.json`. Printout `l54_out.txt`.
`l54_frame.py` is y2_model.py with three marked changes: seasons through 2025, the frame saved, last-4-game sums.

**Step 0:** exact. All 98 published QBs (classes 2011-2025): every weekly odds value, now, now12, proj and games played.

**Change:** QB PPG becomes 0.5 x season PPG + 0.5 x his last 4 counted games' PPG (same games rule: a pass or a carry).

| Check (84 QBs, classes 2011-2023, held out by class) | Result |
|---|---|
| Season end, 20+ | 0.4742 -> 0.4521 (-0.0221; 90% -0.0397 to -0.0057), 8 of 13 classes |
| Without the most helpful class (2020) | -0.0181 |
| Walk-forward 2016-2023 | -0.0209 |
| 16+ (starter line) | -0.0133 |
| After games 8 and 12 | -0.0042 |
| 50%+ band, said / did | 62 / 57 (shipped 63 / 56) |
| AUC (6+ game QBs) | 0.806 -> 0.821 (0.660 -> 0.681) |

**Verdict: PASS**, so this goes on February's F6 list. Read it with two cautions:
- **Same data, not new evidence.** Gemini picked this input as the best of 12 QB tries on these same classes. This run
  shows the result is real in our own code, not that it will hold up. The first unseen sample is the 2024 class once
  2026 is final: 6 QBs. That can catch a disaster, not prove a gain.
- **Gemini's 2024-2025 printout left out the last-4 games** for those classes (its last-4 column was blank, so its "new"
  odds were the old inputs refit). The real rookie-end changes: Daniels 82 -> 85%, Nix 63 -> 68%, Shough 24 -> 28%,
  Ward 63 -> 65%, Williams 71 -> 67%, Maye 49 -> 46%.
- Not tested: y2_stage2.py starts from these odds, so its QB fit would need a recheck before anything ships.
