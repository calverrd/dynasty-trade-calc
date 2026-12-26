# Prospect Section 2 Shadow Tests — Complete 8-for-8 (`2011–2023`, Dec 26 2026)

**Status:** All 8 ideas tested on `2011–2023` only. **Zero `2024–2026` outcomes read, no live or Beta model files modified.** Updated after Claude's check at [`scripts/backtests/shadow2_check/README.md`](../../scripts/backtests/shadow2_check/README.md).

**Bottom line:** **7 of 8 drop or keep the live model** (pending Fable's sign-off on the drops before removing them from the January list). Only **#2 (WR EPA/target)** stays as frozen for January — **not a pass yet** (`+0.0030`, `2/6c` on `2005–2010` in `REGISTER.md`, and `no3` cuts the nested gain in half).

---

## 1. Corrections Applied from Claude's `shadow2_check` (`0cf4c5c`)

1. **Corrected TE `cap22` code committed:** [`te_cap22_check.py`](te_cap22_check.py) + verbatim output [`te_cap22_out.txt`](te_cap22_out.txt) reproduce `TE 17+` with exact `rbte_model.py` median imputation (`0.1912 → 0.1805`, `−0.0107 [−0.0197, −0.0021]`, `9/13c`, `WF −0.0081`), fixing `run_shadow_8.py`'s `fillna(0)` bug (`+0.0043`).
2. **#4 (recruiting) & `RB+TE` pooled `early_declare` restated:** My earlier two-step offset refit added `+0.0017` / `+0.0038` level-refit loss even with no feature (`0/13c`). Claude's proper single-fit pooled check (`shadow2_check/out.txt`) shows both are **flat, not "clearly worse"**: recruiting **`+0.0009 [−0.0009, +0.0026]` (`5/13c`)**, `RB+TE early_declare` **`+0.0019 [−0.0021, +0.0061]` (`8/13c`)**. Verdicts stand: **drop both**. Do not reuse the two-step offset refit.
3. **#2 (WR EPA/target) `2005–2010` caveat included:** `REGISTER.md` already records **`+0.0030` (`2/6c`)** on `2005–2010` for the frozen WR EPA form. It stays as frozen for January with no tuning changes — **not a pass yet**.

---

## 2. Complete 8-for-8 Scoreboard (`2011–2023`, zero `2024–2026` outcomes)

Population: `WR 414`, `RB 283`, `TE 183`, `QB 150`. All CIs are 90% class-bootstrap (`n = 3,000`); `sfp` = exact two-sided sign-flip `p` across 13 class means. Negative = better.

| # | Idea | Result (`2011–2023`) | Verdict | Script |
|---|---|---|---|---|
| **1** | **QB sack rate** (`sacks / (att + sacks)`, within-season pct + flag) | Valid PBP: 13 of 14 seasons (`2013` = `29` sacks, flagged missing). YoY `r = +0.466` (`540` pairs, `200+` att). Coverage **`129/150` (`86.0%`)**, `2014`: `0/14`. **`20+ Y1–3`** (`base = 0.3296`): `+sk_pct +flag` **`+0.0062 [+0.0043, +0.0082]`** (**`0/13c`**, `sfp = 0.000`, `WF +0.0045`, `R1–3 +0.0139`, `no3 +0.0080`, `valid-only +0.0058` `0/12c`, 200-trial shuffle **`p = 0.3284`**). `+sk_rate +flag`: `+0.0034` (`5/13c`). `16+ Y1–3`: `+0.0049 [+0.0008, +0.0090]` (`4/13c`). | **Drop** | [`phase2_qb_sacks.py`](phase2_qb_sacks.py) |
| **2** | **WR EPA / target** (`JANUARY_SPEC.md`, exact `peak = max yard_share`, `6+g`/`30+tgt`) | Coverage **`378/414` (`91.3%`)**. **B2S RPS (`base = 0.0624`):** smooth bowl `{1.0: −0.0011, 0.9: −0.0018, 0.8: −0.0021, 0.7: −0.0022, 0.6: −0.0020}`. Fixed `d = 0.7`: **`−0.0022 [−0.0035, −0.0009]` (`10/13c`, `sfp = 0.015`)**, `R1–3 −0.0047`, `WF −0.0022` (`6/8c`), 200-trial 5-`d` shuffle `p = 0.0050` (`1/201`). **Nested `d` (`{0.6:2, 0.7:3, 0.8:8}`):** **`−0.0013` (`9/13c`)**, `no3 −0.0006` (`Diggs, Hilton, Waddle`), eras `11–16 −0.0006` / `17–23 −0.0018`. **Step 6 ablation:** `cy`-only `−0.0001` (`sfp = 0.863`), `EPA×0.7^(cy-1)` vs `cy`-only **`−0.0021 [−0.0035, −0.0006]` (`11/13c`, `sfp = 0.046`)**. **`Y1–3 14+` LL:** **`−0.0140 [−0.0226, −0.0055]` (`10/13c`, `WF −0.0094`)**; `EVER 14+` LL `−0.0095` (`7/13c`). **Prior out-of-era (`REGISTER.md`):** **`2005–2010` `+0.0030` (`2/6c`)**. | **Keep as frozen for Jan (not a pass yet)** | [`phase1_5_3_2.py`](phase1_5_3_2.py) |
| **3** | **WR breakout (games-played shares, `20% / 6g`)** | YoY `r = +0.638` (`6,864` pairs). Coverage **`377/414` (`91.1%`)**; `27` flips vs live `eb` (`26` new `1`, `1` new `0`). `Y1–3 14+` LL: **`+0.0028 [−0.0024, +0.0076]` (`5/13c`, `sfp = 0.376`)**, `WF −0.0033`. `B2S RPS`: **`+0.0007 [−0.0001, +0.0016]` (`5/13c`, `sfp = 0.210`)**. *(Side note: dropping `eb` entirely gave `Y1–3 14+` `WF −0.0255`, `B2S RPS +0.0007` — note for January's F2.)* | **Drop** | [`phase1_5_3_2.py`](phase1_5_3_2.py) |
| **4** | **Recruiting rating, pooled** (`cfb_recruits.csv.gz`) | Coverage `2011–2023`: `76.5%–82.7%`; **`2026` drafted: `53.3%–71.4%`**. Claude's single-fit pooled check (`shadow2_check/out.txt`): **`+0.0009 [−0.0009, +0.0026]` (`5/13c`, `sfp = 0.463`, `WF +0.0010`)**. | **Drop** (flat; agreed w/ Claude) | [`check.py`](../../scripts/backtests/shadow2_check/check.py) |
| **5** | **QB career starts (`15+` att)** | Coverage **`149/150` (`99.3%`)** (only `Trey Lance` FCS missing). **`20+ Y1–3`:** `−0.0013 [−0.0068, +0.0046]` (`8/13c`, `sfp = 0.635`, `WF +0.0002`, `no3 +0.0025`, 200-trial shuffle **`p = 0.1741`**). `log1p(starts)`: `+0.0049`. `16+ Y1–3`: `−0.0006` (`7/13c`, `no3 +0.0026`). | **Drop** | [`phase1_5_3_2.py`](phase1_5_3_2.py) |
| **6** | **RB shared backfield (`teammate_dc`)** | `EVER 15+`: `+0.0006 [−0.0005, +0.0017]` (`5/13c`). `Y1–3 15+`: `+0.0005` (`6/13c`). `Y1–3 12+`: `+0.0024 [+0.0004, +0.0048]` (`5/13c`). | **Drop** (agreed w/ Claude) | [`run_shadow_8.py`](run_shadow_8.py) |
| **7** | **TE yard share, cap 22%** *(exact median-imputed `rbte_model.py`)* | `12+ EVER` (`32` hits): **`+0.0050 [−0.0026, +0.0133]`** (`8/13c`, `WF +0.0026`). `12+ Y1–3` (`30` hits): **`+0.0048 [−0.0022, +0.0159]`** (`8/13c`). **`17+ EVER` (`9` hits, live):** **`−0.0107 [−0.0197, −0.0021]`** (`9/13c`, `WF −0.0081`). `17+ Y1–3` (`4` hits): **`−0.0065`** (`8/13c`). | **Drop at `12+`; keep live `17+`** | [`te_cap22_check.py`](te_cap22_check.py) |
| **8** | **WR pick vs class rank** | Trigger did not fire (`corr(n_r1, hits−exp) = −0.154`, `corr(n_r12) = +0.242`); `+resid` `+0.0051` (`4/13c`, `WF +0.0110`). | **Drop** (agreed w/ Claude) | [`run_shadow_8.py`](run_shadow_8.py) |

*Also checked (`jan_ideas_lab #2`):* `RB+TE` pooled `early_declare` — Claude's single-fit pooled check: **`+0.0019 [−0.0021, +0.0061]` (`8/13c`, `WF +0.0008`)** — **flat, drop** (agreed w/ Claude).

---

## 3. Where I'd Look Hardest for My Own Error

1. **#2 WR EPA full replay & `2005–2010` reversal:** The 200-trial shuffle above only replayed the 5-`d` grid, NOT the full `~20`-variant `tests 4–6` search (`JANUARY_SPEC.md §4` requires 1,000 trials replaying all of tests 4–6). And `REGISTER.md` shows **`+0.0030` (`2/6c`) on `2005–2010`** — so keep it frozen, not promoted.
2. **#1 QB sack rate `2013` / `2014` class gap + `0/13` null diagnostic:** `play_by_play_2013.csv` has only `29` sacks marked, so the entire `2014` QB class (`0/14`) was flagged missing — however `valid-only (n = 129)` was still **`+0.0058` (`0/12c`)** on `20+`. Follow-up null check (verifying `phase2_qb_sacks.py` did **not** use the two-step level-refit bug):
   - `NULL: constant-0 col` (same single-fit `C = 0.3` path): **`+0.0000`** (`0/13` better, `0/13` worse). *(By contrast, the two-step level-only refit — not used in `phase2` — loses `+0.0098` `1/13` on `20+`, `+0.0071` `2/13` on `16+`.)*
   - **`20+ Y1–3` (`30` hits, `base = 0.3296`):** `sk_pct` alone **`+0.0041` (`0/13c`)**, `sk_rate` alone **`+0.0014` (`6/13c`)**, `sk_miss` alone **`+0.0023` (`6/13c`)**, `sk_pct + sk_miss` **`+0.0062` (`0/13c`)**. Mean std coef(`sk_pct` alone) = **`−0.002` (range `[−0.098, +0.086]`)**. Compare 200× pure random noise (`C = 0.3`): 1-col **`+0.0023` (median `+0.0031`)**, 2-col **`+0.0050` (median `+0.0056`)**.
   - **`16+ Y1–3` (`38` hits, `base = 0.3407`):** `sk_pct` alone **`+0.0078` (`3/13c`)**, `sk_rate` alone **`+0.0058` (`5/13c`)**, `sk_miss` alone **`−0.0023` (`8/13c`)**, `sk_pct + sk_miss` **`+0.0049` (`4/13c`)**. Mean std coef(`sk_pct` alone) = **`−0.064` (`[−0.164, +0.082]`)**. Compare 200× noise: 1-col **`+0.0025`**, 2-col **`+0.0051`**.
   - **Read:** `+0.0062` is **pure near-zero noise**, not a strong harmful signal and not the two-step refit fault. Verdict stands: **drop**.
3. **#3 WR breakout denominator:** Used sum of team players' `receivingYards` in games the WR appeared (with `ry`, matching `player_box`). A game where a WR played snaps without a target/catch (`0` receiving row) isn't counted in `games`, which matches ESPN box availability — and `eb_gp` still flipped `26` players earlier and hurt both metrics.
4. **#7 `TE 17+` power:** Only `9` EVER / `4` Y1–3 hits — well below the power to prove `cap22` beyond `pick + heavy`; we're simply keeping the live split unchanged.
5. **Pre-label-switch baseline:** All tests used today's inputs before January's `Years 1–3` label refit. None of the 7 drops should change meaningfully after the refit, pending Fable's sign-off.
6. **Reproducibility:** `phase1_5_3_2.py` and `phase2_qb_sacks.py` take `<CFB_RAW_DIR>` as a CLI arg and pull public `sportsdataverse-data` CSV/parquet releases (`2006–2022` only; `phase2` deletes each raw PBP CSV right after extracting sacks).
