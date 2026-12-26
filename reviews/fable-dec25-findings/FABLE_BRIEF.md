# Fable Brief — Dec 25, 2026 Findings Audit

**Repo ref:** `calverrd/dynasty-trade-calc`, branch `swarm/dec-updates` at `a9bb3dc` (also open: PR #1 `agents-md`, PR #2 `weather-tab-updates` `376ca2e`).
**Hard rule check (`CLAUDE.md`):**
- Until NFL Week 18 ends, **only bug fixes, wording, and tests** reach `main`. No model, number, or ranking changes go live before Week 18.
- **2024–2026 NFL outcomes were NEVER read or scored** for Prospects 2.0 or Rookies 2.0 (`yr <= 2023` strictly).

## What's in this zip
Code (`.py`) and raw stdout printouts (`.txt`) from four scratch labs:
- `prospects_lab/` — Prospects 2.0 Rounds 1–3 + Breakout Score follow-up + deep checks (`yr <= 2023`).
- `rookies_lab/` — Rookies 2.0 Rounds 1–2 + snap-efficiency fix + `1999–2010` anti-overfitting audit (`yr <= 2023`).
- `usage_lab/` — Usage Score (`US3`/`RF3`/`RF4_W`) `2020–2025` holdout scripts & output.
- `weather_lab/` — 27-year weather audit scripts (`2000–2026`).

*(Large `.pkl` caches and raw CSV downloads omitted to keep the zip small; `prospects_lab` and `rookies_lab` scripts read the repo's `origin/main:scripts/backtests/{prospects_v3,rookies_v2}/*.csv` plus `nflverse` `draft_picks.csv`.)*

## Shortlist to Audit (Discovery — Pre-Register for January `2024–2026` Exam)
1. **Prospects 2.0 (`yr <= 2023`, `2011–2023` LOCO, `2016–2023` WF, `2005–2010` read-only cross-era):**
   - **QB `cmp_z_p3 + lstarts`** (`lp + rsh + causal prior-3-yr z(cmp_final) + log_starts`): `11–23 LL 0.3296 → 0.2895` (`−0.0401`, −12.2% vs `LIVE`, −16.9% vs `DC_ONLY 0.3504`), `Brier 0.0990 → 0.0901`, `AUC 0.868 → 0.919`, `11–17 −0.0462`, `18–23 −0.0331`, `no3 −0.0184`, `WF −0.0285` (5/8), **`0/100` shuffle (`p=0.00`)**. Caveat: `05–10` (`2` hits at `20+`) `+0.0068` (`16+`) / `+0.0173` (`20+`). Fallback `+ lstarts` alone: `−0.0054` (`05–10 −0.0149 / −0.0223`, `p=0.06`).
   - **RB `wyd_car`** (on `LIVE_RB`): `−0.0037` (`−0.0186` vs DC, `9/13`, `WF −0.0050`, `05–10 −0.0108`, `p=0.08`). Binary `C=0.3 + wyd_car`: `−0.0118` (`WF −0.0212`, `05–10 −0.0006`, `AUC 0.871`).
   - **TE `prog_te_10y`** ("TE-U"): `−0.0064` (`−0.0109` vs DC, `8/13`, `WF −0.0051`, `05–10 −0.0005`, `p=0.06`).
   - **TE `ryd_adj`** (age+SOS-adj receiving yds/team pass att, zero tuned cutoffs): `−0.0060` (`90% CI [−0.0112, −0.0004]`, `8/13`, `WF −0.0060`, `05–10 −0.0023`, `p=0.05`). Stacked with `prog_te_10y`: `−0.0131` (`AUC 0.885`, `WF −0.0110`, `05–10 −0.0037`, `p=0.03`).
   - **WR `tm_2yr_pos`** (drafted WR teammates `[yr-1, yr]`): `−0.0052` (`11–17 −0.0042`, `18–23 −0.0065`, `WF −0.0055`, **`1/100` shuffle `p=0.01`**); reversed on `05–10` (`+0.0103`).

2. **Rookies 2.0 (`yr <= 2023`, `gP >= 2`, `2011–2023` LOCO, `2016–2023` WF, unseen `1999–2010` w/ `lp` prior):**
   - **QB `cmp_z_p3 + lstarts` prior + `ppg_exp(λ=0.20)`**: `LL 0.3956 → 0.3326` (`−0.0630 [−0.1170, −0.0112]`, −15.9%), `Brier 0.1143`, `AUC 0.919`, `RPS 0.6353`, `WF −0.0713`, `9/13`, `no3 −0.0111`. `ppg_exp` alone: `−0.0342`, `p=0.01`, smooth monotonic across `λ=0.00..0.40`. (`99–10` has only 4 QB hits at `20+`.)
   - **TE `ppg_exp(λ=0.10..0.15)`**: `−0.0093` at `λ=0.10` (`p=0.01`, `AUC 0.917`, `WF −0.0167`), smooth on BOTH `11–23` and unseen `99–10` (`n=126/11`, `−0.0011..−0.0057`). Caveat: `11–23 no2 = +0.0030` (`6/13`, driven by McBride/Kraft).

## Already Rejected (Do Not Re-Try)
- **Prospects 2.0:** combine drills, broad Power-5 / all-offense program strength, ZAP-proxy swaps, `WR clip(prod, −1.0)` (clips 59.7%, `p=0.18`), RB breakout proxies.
- **Rookies 2.0:** `TE spike_rate >= 12 PPG` (jagged + reversed on `99–10`), `RB/QB C_go=0.3` (reversed on `99–10` + `no3`/`no5` flipped), `QB last4_ppg` (`no3 +0.0001`), snap-efficiency proxies (`ryd/snap`, `tgt/snap`, `pts/snap`, `u/snap`, `touch/snap` on `2012–2023`, raw snaps include blocking).
- **Usage Score:** `C0`, `C1`, `C2` all missed the frozen `>=5/6` seasons bar on `2020–2025`.
- **Weather:** splitting `10–14` / `15–19 mph` hurt OOS `2010–2026` (`pass corr 0.1460 → 0.1426`). Only PR #2's wording changes are live-ready.

## Specific Things for Fable to Audit
1. Check `rookies_lab.py` / `audit_rookies_overfit.py`: `ppg_exp` currently overrides `shown()` without empirical-Bayes shrinkage on the weighted average — verify whether shrinking the recency-weighted PPG preserves the QB/TE gain and pick one fixed `λ` before January.
2. Check `check_qb_deep.py` for any subtle leakage in `cmp_z_p3` (uses `yr-3..yr-1` only) and note that 2026/2027 inputs need the same rolling `cfb` completion-% table.
3. Check multiple-testing risk on TE (`n=13–14` hits) and RB `wyd_car` (`p=0.08`) before locking the January `2024–2026` exam plan (remember: **8 looks/year budget** in `REGISTER.md`).
4. Review PR #2 (`weather-tab-updates`, `376ca2e`, wording-only) as the only item eligible to merge to `main` before Week 18 ends.
