# Prospect Section 2 Shadow Tests (`2011–2023`, Dec 26 2026)

**Status:** Shadow check only (`yr <= 2023`). **Zero `2024–2026` outcomes read, no live or Beta model files modified.** Follows `dynasty-model-gate` and `CLAUDE.md` rules 2, 3, 4, 5, 11.

**Verdict in one line:** Of the 5 ideas runnable offline from the repo's cached data, **only #2 (WR EPA/target)** shows real signal (`−0.0009` nested / `−0.0015` fixed `d = 0.7`, 200-trial 5-`d` shuffle `p = 0.0149`, Rounds 1–3 `−0.0032`). **#4 (recruiting rating, pooled)**, **#6 (RB `teammate_dc`)**, **#8 (WR pick vs class rank)**, and **`RB+TE` pooled `early_declare`** all lost to the live baselines. **#7 (`TE cap22`)** confirms the live split (`cap22` hurts `TE 12+`, helps `TE 17+` on `9` EVER / `4` Y1–3 hits). **#1 (QB sack rate)**, **#3 (WR game-level breakout)**, and **#5 (QB career starts `15+` att)** are blocked on external college PBP/box files not cached in this VM.

---

## 1. Setup & Baseline Parity

- **Population:** Drafted players, classes **`2011–2023`** only (`WR 414`, `RB 283`, `TE 183`, `QB 150`; `assert (yr <= 2023).all()`). Zero `2024–2026` outcomes read (`2026` rows used strictly for input-coverage checks, outcome columns dropped).
- **Sources:** `data/predraft_dataset.csv`, `data/predraft-{wr,rb,te,qb}.json`, `scripts/backtests/b2s_migration/b2s_dataset.csv` (`y1, y2, y3, b2s`), `scripts/backtests/prospect_ideas_lab/out/epa_input_fbs.csv.gz`, and `data/college/cfb_recruits.csv.gz`.
- **Targets:** Both shipped `ever` labels (`up`/`safe`) and `Years 1–3` labels from `b2s_dataset.csv` (`WR 14+` `56` hits, `RB 15+` `42` hits, `TE 12+` `30` hits, `QB 20+` `30` hits); WR EPA primary is B2S RPS across rungs `[10, 12, 14, 16, 18, 20]`.
- **LOCO baseline parity vs shipped JSON `oof` (`2011–2023`):**
  - `WR up` (`14+` ever): `ll = 0.3344`, `AUC = 0.8426` vs shipped `0.3340` / `0.8429`
  - `RB up` (`15+` ever): `ll = 0.3475`, `AUC = 0.8134` vs shipped `0.3436` / `0.8157`
  - `TE safe` (`12+` ever, `ph`): `ll = 0.3394` vs shipped `0.3385`
  - `TE up` (`17+` ever, `p2`, **median-imputed `ms`**): `ll = 0.1805` vs shipped `0.1784`
  - `QB up` (`20+` Y1–3): `ll = 0.3296`, `AUC = 0.8675` vs shipped `0.3296` / `0.8679`
- **Re-run:** `python3 reviews/prospect_shadow_2/run_shadow_8.py` (uses `REPO_DIR` or repo root automatically; note `run_shadow_8.py`'s initial TE parity line prints `fillna(0)` — the corrected median-imputed TE `cap22` numbers below were rerun with exact `rbte_model.py` median imputation, and the fast NumPy IRLS 200-trial WR EPA shuffle replaces the slow sklearn loop).

---

## 2. Results — All 8 Ideas (Section 2 Order)

All CIs are 90% class-bootstrap (`n = 3,000`); `sfp` = exact two-sided sign-flip `p` across the `13` class means (`2^13 = 8,192`). Negative = better.

| # | Idea | Shadow Result (`2011–2023`) | Verdict |
|---|---|---|---|
| **1** | **QB sack rate** | Needs college PBP CSVs (~0.5 GB/season, not cached on VM) | **Blocked (external data)** |
| **2** | **WR EPA / target** (`JANUARY_SPEC.md`, proxy peak = `max receiving_yards`, `6+g`/`30+tgt`, `cy` from `rc_yr`) | Coverage: `378/414` (`91.3%`), `2026`: `48/50`. Nested `d` B2S RPS: `0.0619 → 0.0610`, **`−0.0009 [−0.0023, +0.0004]`** (`9/13c`, `sfp = 0.247`; `d` chosen: `{0.6: 3, 0.7: 9, 0.8: 1}`). Fast IRLS fixed `d = 0.7` (`base = 0.0624`): **`−0.0015`** (smooth bowl: `1.0: −0.0001, 0.9: −0.0008, 0.8: −0.0014, 0.7: −0.0015, 0.6: −0.0014`); **200-trial 5-`d` shuffle** (`yr × rd_band`): shuf mean `+0.0002`, min `−0.0022`, **`p = 0.0149` (`3/201`)**. Rounds 1–3 (`n = 173`): **`−0.0032`**. Step 6 ablation (`0.7^(cy-1)` alone, no EPA): `−0.0002 [−0.0016, +0.0014]` (`8/13c`, `sfp = 0.793`); `EPA×0.7^(cy-1)` vs `cy`-only: `−0.0014 [−0.0029, +0.0000]` (`9/13c`, `sfp = 0.170`). `EPA pct` alone (`d = 1.0`): `−0.0001` (`sfp = 0.821`). `Y1–3 14+` LL: `−0.0033 [−0.0103, +0.0041]` (`8/13c`, `sfp = 0.508`). | **Only live lead** — run full `JANUARY_SPEC.md` in Jan |
| **3** | **WR breakout (games played only)** | Needs game-level ESPN receiving shares (not cached on VM) | **Blocked (external data)** |
| **4** | **Recruiting rating, pooled** (`cfb_recruits.csv.gz`, within-season `grade` pct + `unrated`) | Coverage `2011–2023`: `WR 335/414 (80.9%)`, `RB 234/283 (82.7%)`, `TE 140/183 (76.5%)`, `QB 120/150 (80.0%)`. **`2026` drafted:** `WR 30/50 (60.0%)`, `RB 15/21 (71.4%)`, `TE 16/30 (53.3%)`. Pooled (`n = 1,030`, `158` hits, mean coef `+0.021`): `0.3119 → 0.3149`, **`+0.0029 [+0.0011, +0.0051]`** (`2/13c`, `sfp = 0.045`), WF `2016–2023`: `+0.0034 [+0.0006, +0.0063]` (`2/8c`), eras `11–16 +0.0038` / `17–23 +0.0022`, `no3 +0.0040`. By pos (report-only): `QB +0.0010`, `RB +0.0023`, `WR +0.0057`, `TE −0.0006`. | **Drop (worse)** |
| **5** | **QB career starts (`15+` att)** | Needs ESPN player box CSVs (not cached on VM; Dec 25 audit already found nothing in `log_starts`) | **Blocked (external data)** |
| **6** | **RB shared backfield (`teammate_dc`)** | Nonzero `131/283 (46.3%)`, `corr(log_pick) = −0.158`, `2026`: `10/21`. `EVER 15+`: `0.3475 → 0.3481`, `+0.0006 [−0.0005, +0.0017]` (`5/13c`, `sfp = 0.508`), WF `−0.0007`, `no3 +0.0013`. `Y1–3 15+`: `0.3140 → 0.3146`, `+0.0005 [−0.0006, +0.0018]` (`6/13c`, `sfp = 0.579`), WF `+0.0023`, `no3 +0.0012`. `Y1–3 12+`: **`+0.0024 [+0.0004, +0.0048]`** (`5/13c`). | **Drop (flat / worse)** |
| **7** | **TE yard share, cap 22%** *(exact median-imputed `rbte_model.py`)* | Coverage: `165/183 (90.2%)`. **`12+ EVER` (`n = 32` hits):** `0.3394 → 0.3444`, **`+0.0050 [−0.0026, +0.0133]`** (`8/13c`, `sfp = 0.401`, WF `+0.0026`). **`12+ Y1–3` (`n = 30`):** `0.3153 → 0.3201`, **`+0.0048 [−0.0022, +0.0159]`** (`8/13c`, `sfp = 0.537`, WF `−0.0008`). **`17+ EVER` (`n = 9`, live):** `0.1912 → 0.1805`, **`−0.0107 [−0.0197, −0.0021]`** (`9/13c`, `sfp = 0.111`, WF `−0.0081`). **`17+ Y1–3` (`n = 4`):** `0.1098 → 0.1033`, **`−0.0065 [−0.0116, −0.0016]`** (`8/13c`, `sfp = 0.112`, WF `−0.0057`). *(Check `heavy` on `12+ Y1–3`: `pick → pick+heavy` `0.3283 → 0.3153`, **`−0.0130 [−0.0202, −0.0060]`**, `10/13c`, `sfp = 0.009`.)* | **Keep live split** (`cap22` on `17+` only, OFF `12+`; tiny `n = 9/4` hits) |
| **8** | **WR pick vs class rank** (`log_pick − fit(log_rank)`) | Class-total check: `corr(n_r1, hits−exp) = −0.154`, `corr(n_r12, hits−exp) = +0.242`. `Y1–3 14+` (`base = 0.3020`): `+resid` **`0.3071`**, **`+0.0051 [+0.0010, +0.0102]`** (`4/13c`, `sfp = 0.045`, WF `+0.0110`, Rounds 1–3 `+0.0117`). Swap `lr → log_pick`: `0.3101`, `+0.0081 [−0.0051, +0.0220]` (`5/13c`, Rds 1–3 `+0.0154`). | **Drop (worse)** |

**Additional `jan_ideas_lab` items checked on the side:**
- **`#2` `RB+TE` pooled `early_declare` (`Y1–3`, `n = 466`, mean coef `−0.130`):** **`+0.0057 [+0.0010, +0.0108]`** (`5/13c`, `sfp = 0.069`; `RB +0.0079`, `TE +0.0025`) — **worse**.
- **`#7` raw `log_pick` slopes (report-only, `2011–2023`):** `WR −1.090`, `RB −1.392`, `TE −1.487`, `QB −0.831` (`mean = −1.200`).

---

## 3. Where I'd Look Hardest for My Own Error

1. **WR EPA peak-season proxy:** Because `seasons.pkl` is not cached in this VM, `wr_epa_peak()` used `max receiving_yards` (`6+g, 30+tgt`) instead of `freeze_epa_form.py`'s `max yard_share`, and inferred `college_year` from `cfb_recruits` first fall when matched. That likely explains part of why our nested gain was `−0.0009` vs `JANUARY_SPEC.md`'s expectation (`~−0.002`). Re-run with exact `seasons.pkl` in January.
2. **WR EPA shuffle scope:** The 200-trial shuffle only replayed the 5-value `d` grid `{1.0, 0.9, 0.8, 0.7, 0.6}`, NOT the full `~20`-variant `tests 4–6` search (`JANUARY_SPEC.md §4` requires 1,000 trials replaying all of tests 4–6).
3. **`TE cap22` imputation sensitivity:** Using `fillna(0)` instead of `rbte_model.py`'s training median flipped `TE 17+` from `−0.0107` to `+0.0043`! Always match `rbte_model.py`'s median imputation. Also note `TE 17+` rests on only `9` EVER / `4` Y1–3 hits — well under the power to prove `cap22` beyond `pick + heavy`.
4. **Recruiting `match_recruit()` name join:** Joined by normalized name + recruit season window `[yr−6, yr−2]` with position preference, yielding `76.5%–82.7%` rated coverage on `2011–2023` and only `53.3%–71.4%` on `2026`. `unrated` + `rc_pct` were fit together with `l2 = 5.0` offset regression; a cleaner roster-ID join (`cfb_recruits` → ESPN ID) or `grade` alone (no `unrated` flag) could differ slightly, though the `2026` coverage gap is already a serious warning.
5. **No `2024–2026` check:** Strictly locked to `2011–2023`; `2024` awaits post-Week 18 settlement.
