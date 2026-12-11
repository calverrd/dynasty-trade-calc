# Top-down projection lab (Dec 10 2026)

Fable's lab (Dec 9), re-run here before the live test in `scripts/proj/scorecard.py`. Walk-forward 2022–2026, our half
of the projection only (no Sleeper history is reachable), miss = mean absolute error in PPR points.

Run from a scratch folder holding these files:

1. `build_proj.py` with one line added after the training frame is built (`import bt; bt.run(df, train, F, POS, games, locals().get("out")); return`),
   and `get()` reading cached files: `PROJ_LOCAL_IDS=1 python build_proj.py RAW_DIR out.json` → `train.pkl`, `games.pkl`, `out.pkl`, `F.pkl`.
2. `python pl_base.py` → the live recipe, walk-forward (`preds.pkl`, `D.pkl`). Fable's full `pl.py` adds the one-change-at-a-time tests.
3. `python td.py` → scaling to the line total at several strengths; `python td2.py` → with ranking and the small changes.
4. `python live_sum.py` → the same step when the team sum is the live-style projected set (everyone who played for the
   team in its last 4 weeks, minus Out / Doubtful), as the site would have it before kickoff.

Results here (data through 2026 Week 12): live recipe 4.729; scaled to the line at half strength 4.700 (−0.028, 5 of 5
seasons; starters ranked 0.409 → 0.424); with Fable's small changes 4.681. Team target = 25.7 + 2.63 × implied team
total. Live-style sum: about 3 projected players a team don't play (16.6 projected points), so scaling to the raw sum
projects everyone about 0.6 low (miss 4.646, which only looks better); dividing out the played share (0.854, steady
2022–26) gives −0.016 (4 of 5). The live test grades all three ways on real snapshots.

5. `python pace.py` (Fable, Dec 10) → team plays and pass-rate inputs (season and last 4, the opponent's side, and the
   combined "expected" numbers). Re-run here: 4.729 → 4.736 with all 11 (better in 0 of 5 seasons), 4.736 with the 3
   combined ones; with the top-down step 4.702 against 4.700 without them. Expected plays track actual plays at only
   0.14 (pass rate 0.27). Not added: the betting line already carries it.

6. `python blend_groups.py train.pkl F.pkl RAW_DIR REPO` (Dec 11, patch 112) → Fable's fresh-eyes form: the step on the
   BLENDED number (Sleeper's archived projections, shipped weights), run (RB) and pass (QB / WR / TE) groups, target
   a + b × implied + c × spread, walk-forward 2022–2025. Needs FIRST_TRAIN = 2020 in step 1. Re-run here: blend 4.586 →
   4.569 with the sum over players who played, 4.559 with the live-style sum (every player Sleeper projected) corrected
   by the median played share (run 1.0, pass 0.97); 4 of 4 seasons; start/sit 56.89% → 57.41%; bias −0.16 → −0.23.
   Correcting by the ratio of totals instead (0.971 / 0.957) gives 4.569 with bias −0.15. Fable had 4.585 → 4.568 / 4.558.
   The live test grades both corrections as `top_down_blend_test`.
