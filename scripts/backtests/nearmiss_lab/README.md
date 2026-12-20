# Near-miss retests (Dec 20 2026, lab only)

The tests that came close before, reworked. Round 1 (items 1–11) and round 2 (new angles on round 1's close calls)
are both pre-registered in PLAN.md, filed before their runs. Outputs are in `out/`. Nothing here changes the site.

| Item | Position | Best result | Verdict |
|---|---|---|---|
| 1 ESPN in the weekly blend | WR | fitted 0.25–0.3: MAE −0.021 [−0.035, −0.008], 3/3 | pass (pregame check pending) |
| 1 | TE | a third each: −0.024, 4/4; fitted 0.3 −0.026, 3/3 | pass (pregame check pending) |
| 1, R2-C | QB | fixed 0.25 shift: −0.020 [−0.043, +0.003], 4/4 | near miss |
| 1 | RB | — | no |
| 2 garbage-free shares | WR | target shares 0.10–0.90 added: −0.0068 [−0.0100, −0.0035], 5/5 | pass |
| 2, R2-B | TE | shares add nothing; TE-only training (reference line) −0.0246 | lead: own test in January |
| 2 | QB / RB | RB carry shares +0.0081 | no |
| 3, R2-A EPA per target | TE | EPA × yard share −0.0002, 10/13 | no |
| 4, R2-G tiered fits | RB | −0.0007, crosses 0 | no |
| 5–7 on top of WR EPA | WR | all within ±0.0002 | no |
| 8, R2-E cap share, young | WR | −0.0055, crosses 0; cap share ≈ draft slot (corr −0.59) | no |
| 8, R2-F paid competition, young | TE | Years 1–4 −0.0066 [−0.0149, +0.0010], 12/17 | near miss |
| 9 QB quality, young | WR / TE | within ±0.0016 | no |
| 10, R2-D QB simulated ranks | QB | +0.22 top-12 hits a week, crosses 0; +0.08 with 2022 in | no |
| 11 team-range leans | all | 2025 still 28–30% below P20 | no |

## Where I'd look hardest for my own error
- These are second looks: a pass here is a January challenger, not a change. It has to hold on 2026.
- R2-B's TE-only line was not a planned variant; it needs its own plan before anyone trusts −0.0246.
- ESPN rows are 2022–2025 only (3–4 seasons) and the files may hold post-game projections; J24 Step 0 checks that.
- The exec'd labs set their own `OUT`; each script keeps its path in `MYOUT` (an early run wrote to /dev/null).
