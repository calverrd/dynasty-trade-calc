# R61 Review Brief: `N148` Compete Waiver `missed == 1` Penalty (Dec 26 2026)

**Status:** Read-only research + verification complete. **No live site files modified, zero `2026` data read.** Ready for Claude's review ahead of the January window (per `CLAUDE.md`, no ranking/number changes ship to `main` before Week 18 ends).

**Verdict in one line:** Unpriced free agents who missed exactly 1 team game (`missed === 1`) — even **after** removing `longOut` (`IR/PUP/NFI/SUS`), `unsigned` (`CUT/RET`), and week-`W` injury `Out` — still score **3.1 to 4.2 fewer PPR points** over the next 4 weeks across **13 of 13 seasons (`2013–2025`)**. Discounting `est` by `×0.5` when `missed === 1` (keeping them in the upper tier, unlike `missed >= 2`) improves Top-5 in **13/13 seasons** (`+1.87` Unpriced Proxy, `+2.03` Pool A), Top-10 in **12/13 seasons** (`+0.99` Unpriced Proxy, `+1.47` Pool A), and Spearman in **13/13 seasons** (`+0.0116` Unpriced, `+0.0133` Pool A). Both `DEV` and `HOLDOUT` clear a 200-trial targeted null shuffle over the full 10-multiplier grid at **`p = 0.0050` (`1/201`)**.

---

## 1. Exact Scope, Data, and `index.html` Parity

- **Data sources (zero `2026` data read):**
  - `data/stats/2013.json`–`2025.json` (`13` seasons — all seasons with snap counts; `2012.json` has `0` positive `snp` rows, per `CLAUDE.md` Rule 5).
  - Public nflverse `ros_2013.csv`–`ros_2025.csv` (`100%` `gsis_id` match rate with `data/stats` players in checked years: `2013` `545/545`, `2014` `553/553`, `2015` `568/568`, `2016` `553/553`, `2020` `588/588`, `2024` `582/582`).
  - Public nflverse `inj_2013.csv`–`inj_2025.csv` (week-`W` and week-`W+1` `report_status`: `Out`, `Doubtful`, `Questionable`).
- **Evaluation window:** Weeks `4–13` (`W + 4 <= last_w`, `130` weeks total).
- **Splits:**
  - `EARLY = 2013–2015` (`3` seasons, unseen older-era replication added for Rule 5)
  - `DEV = 2016–2021` (`6` seasons, grid / tuning check)
  - `HO = 2022–2025` (`4` seasons, unseen recent holdout)
  - `ALL = 2013–2025` (`13` seasons)
- **Target:** `tot_next4` = total standard PPR points scored across Weeks `W+1..W+4` (`0` for missed games; missing a game on waivers is a wasted spot). Also checked `ppg(act)` (PPG in games actually played) and `P(0g)` (probability of 0 games in next 4 weeks).
- **Exact `index.html` logic mirrored (`usageMap` L8799–8829, `missedTeamGames` L8891–8896, `usageRedraft` L8897–8910, `renderScout` L9638–9655):**
  - Active-game filter: `(snp > 0) || (car + tgt + att > 0)` (L8823).
  - `missed`: games his last active team `cur_tm` played in `w <= W` with `w > lastW` (byes skipped). Multi-team player-weeks in `2016–2025`: `579 / 49,164` (`1.2%`).
  - `est_html`: **season** mean `xFP/G` over all `xFP` games × `g / (g + 1)` (L8898–8909 — **corrected** from earlier lab drafts that used last-3 `xfpg`). Note: `rate[pos]` scaling cannot be reconstructed without historical FantasyCalc `rdv`, so we also report **scale-free within-position Top-5** below.
  - `LIVE` baseline:
    - `unsigned` (`CUT`/`RET`/`EXE`/`RSN`/`NWT` in week-`W` `ros`) → `0` (lower tier).
    - `missed >= 2` → `0` (lower tier; `stale = unsigned || missed >= 2`, L9641–9642).
    - `longOut` (`RES`/`PUP`/`NFI`/`SUS` in week-`W` `ros`, L6471–6482) with `missed < 2` → `0.3 × est_html` (stays upper tier, L9653).
    - `missed === 1` and not `longOut`/`unsigned` → **`1.0 × est_html`** (no penalty today).
- **Free-agent pool proxies:**
  - **Unpriced Proxy (primary — matches the `est` branch):** outside top `QB 36 / RB 85 / WR 105 / TE 34` by YTD PPR (`n = 29,908` player-weeks across `2013–2025`; `1.84` non-`longOut` `missed == 1` rows/week in Top-10, `9.35`/week in Top-50).
  - **Pool A (sensitivity):** outside top `QB 30 / RB 60 / WR 72 / TE 24` (`n = 39,528`; `1.52`/week in Top-10, `6.49`/week in Top-50).
  - **Deep Pool (`2016–2025` check):** outside top `QB 36 / RB 80 / WR 96 / TE 32`.
- **Re-runnable scripts (in this directory):**
  - `python3 reviews/r61/r61_full_audit.py <RAW_DIR>` (`2016–2025`, `ros`/`inj` breakdown, `no3`, `W4–8`/`W9–13`, 200-trial null shuffle).
  - `python3 reviews/r61/r61_all13.py <RAW_DIR>` (`2013–2025`, full 13 seasons, `longOut drop` & `m2 keep 0.3x` checks, non-degenerate variant assertions).

---

## 2. What `missed == 1` Is Actually Made Of (Not `longOut` / `Out` Confounding)

Because `usageMap()` filters to offensive snaps/volume (L8823), **most `missed == 1` rows are active-roster players who logged 0 offensive snaps (`ACT_0snp`) — special-teamers / buried backups — NOT players already flagged by `longOut()` or `unsigned`.**

**Unpriced Proxy (`2016–2025`, `est_html > 0`, `n = 3,477` `missed == 1` rows; `DEV=2,072`, `HO=1,405`):**

| Week-`W` bucket | `n` | Share | `% 0g next 4` | `tot_next4` | `ppg(act)` | `avg est` | `injW1 == Out` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ACT_0snp` | 2,226 | **64.0%** | 21.5% | 5.44 | 2.70 | 1.93 | 1.8% |
| `other_UNK` | 323 | 9.3% | 35.9% | 6.28 | 3.43 | 2.16 | 4.6% |
| `INA_noinj` | 211 | 6.1% | 48.3% | 3.37 | 3.12 | 2.24 | 2.8% |
| `injW_Out` | 209 | **6.0%** | 31.6% | 6.23 | 3.86 | 2.92 | 41.6% |
| `injW_DQ` | 196 | 5.6% | 26.0% | 7.12 | 3.45 | 2.53 | 9.7% |
| `longOut` | 128 | **3.7%** | 85.2% | 0.80 | 2.90 | 2.62 | 0.0% |
| `DEV` (practice sq.) | 118 | 3.4% | 72.0% | 1.97 | 3.87 | 1.67 | 0.0% |
| `cut/ret` | 64 | **1.8%** | 78.1% | 1.91 | 3.94 | 1.97 | 0.0% |

(Pool A `2016–2025`, `n = 4,253`: `ACT_0snp` `60.0%`, `injW_Out` `8.3%`, `longOut` `4.8%`, `cut/ret` `1.7%`.)

**Matched on `est_html ± 1.0` within same `(season, W, pos)`, non-`longOut` & non-`unsigned` only (`missed == 1` minus `missed == 0`):**

| Pool & Slice | `EARLY 2013–2015` | `DEV 2016–2021` | `HO 2022–2025` | `ALL 2013–2025` |
|---|---|---|---|---|
| **Unpriced:** ALL non-`longOut` `m==1` | **−3.86** `[−4.37, −3.35]` (3/3s) | **−2.78** `[−3.10, −2.47]` (6/6s) | **−2.96** `[−3.30, −2.52]` (4/4s) | **−3.08** `[−3.39, −2.78]` (13/13s) |
| **Unpriced:** `dP(0g)` | +0.25 (3/3s) | +0.12 (6/6s) | +0.13 (4/4s) | **+0.16** `[+0.13, +0.19]` (13/13s) |
| **Unpriced:** `ppg(act)` | −0.27 (3/3s) | −0.46 (6/6s) | −0.37 (4/4s) | **−0.39** `[−0.46, −0.32]` (13/13s) |
| **Unpriced:** NO `injW=Out` | — | −2.61 `[−2.96, −2.25]` (6/6s) | −2.77 `[−3.09, −2.36]` (4/4s) | — |
| **Unpriced:** Healthy `DEV/INA/ACT` | — | −2.82 `[−3.28, −2.33]` (6/6s) | −3.00 `[−3.56, −2.33]` (4/4s) | — |
| **Unpriced:** NO `injW1=Out` (Sunday) | — | −2.51 `[−2.96, −2.05]` (6/6s) | −2.81 `[−3.19, −2.37]` (4/4s) | — |
| **Unpriced:** `injW=Out` only | — | −5.07 `[−6.94, −3.34]` (6/6s) | −5.37 `[−7.36, −3.37]` (4/4s) | — |
| **Pool A:** ALL non-`longOut` `m==1` | **−5.40** `[−5.79, −5.01]` (3/3s) | **−3.70** `[−4.20, −3.15]` (6/6s) | **−4.04** `[−4.58, −3.51]` (4/4s) | **−4.20** `[−4.63, −3.78]` (13/13s) |
| **Pool A:** Healthy `DEV/INA/ACT` | — | −3.72 `[−4.50, −2.98]` (6/6s) | −4.18 `[−4.62, −3.75]` (4/4s) | — |

Raw `missed == 1` vs `missed == 0` `tot_next4` retention (`2016–2025`, non-`longOut`, non-`unsigned`):
- Unpriced: `5.63 / 9.89 = 0.57` (DEV), `5.10 / 9.30 = 0.55` (HO).
- Pool A: `6.67 / 13.39 = 0.50` (DEV), `6.08 / 12.42 = 0.49` (HO).
- Gradient across `missed` (Unpriced DEV): `m==0`: `12.2%` 0g, `9.89` pts → `m==1`: `27.6%` 0g, `5.63` pts → `m==2`: `37.5%` 0g, `4.74` pts → `m>=3`: `52.2%` 0g, `3.85` pts.

---

## 3. Ranking Results (Exact `index.html` Baseline, 13 Seasons `2013–2025`)

All intervals are 90% season-bootstrap CIs (`n = 2,000`).

### A. Unpriced Proxy (outside `36/85/105/34`, `n = 29,908`)

| Split | Rule | Top-5 `Δ` vs `LIVE` `[90% CI]` | Top-10 `Δ` vs `LIVE` `[90% CI]` | Spearman `ρ` |
|---|---|---|---|---:|
| `EARLY 2013–2015` (3s) | `LIVE` | `25.53` | `21.94` | `0.4522` |
| `EARLY 2013–2015` (3s) | `m1 ×0.5` | **+1.83** `[+1.74, +1.91]` (3/3s) | **+1.17** `[+0.82, +1.53]` (3/3s) | **`0.4669`** |
| `EARLY 2013–2015` (3s) | `m1 ×0.3` | +1.98 `[+1.89, +2.07]` (3/3s) | +1.29 `[+0.93, +1.64]` (3/3s) | `0.4716` |
| `EARLY 2013–2015` (3s) | `m1 drop (0)` | +1.98 `[+1.89, +2.07]` (3/3s) | +1.29 `[+0.93, +1.64]` (3/3s) | `0.4733` |
| `DEV 2016–2021` (6s) | `LIVE` | `20.58` | `18.33` | `0.4419` |
| `DEV 2016–2021` (6s) | `m1 ×0.5` | **+1.56** `[+1.14, +1.97]` (6/6s) | **+0.97** `[+0.43, +1.68]` (5/6s) | **`0.4530`** |
| `DEV 2016–2021` (6s) | `m1 ×0.3` | +1.61 `[+1.24, +2.00]` (6/6s) | +1.04 `[+0.50, +1.65]` (5/6s) | `0.4524` |
| `DEV 2016–2021` (6s) | `m1 drop (0)` | +1.61 `[+1.25, +1.99]` (6/6s) | +1.04 `[+0.50, +1.68]` (5/6s) | `0.4268` *(worse)* |
| `HO 2022–2025` (4s) | `LIVE` | `23.26` | `20.33` | `0.4378` |
| `HO 2022–2025` (4s) | `m1 ×0.5` | **+2.38** `[+1.53, +3.20]` (4/4s) | **+0.89** `[+0.26, +1.52]` (4/4s) | **`0.4479`** |
| `HO 2022–2025` (4s) | `m1 ×0.3` | +2.29 `[+1.13, +3.40]` (4/4s) | +0.92 `[+0.29, +1.58]` (4/4s) | `0.4468` |
| `HO 2022–2025` (4s) | `m1 drop (0)` | +2.29 `[+1.13, +3.40]` (4/4s) | +0.92 `[+0.37, +1.58]` (4/4s) | `0.4154` *(worse)* |
| **`ALL 2013–2025` (13s)** | **`LIVE`** | `22.55` | `19.78` | `0.4430` |
| **`ALL 2013–2025` (13s)** | **`m1 ×0.5`** | **+1.87** `[+1.54, +2.24]` (**13/13s**) | **+0.99** `[+0.67, +1.34]` (**12/13s**) | **`0.4546`** |
| `ALL 2013–2025` (13s) | `m1 ×0.3` | +1.91 `[+1.52, +2.32]` (13/13s) | +1.06 `[+0.73, +1.42]` (12/13s) | `0.4551` |
| `ALL 2013–2025` (13s) | `m1 drop (0)` | +1.91 `[+1.53, +2.33]` (13/13s) | +1.06 `[+0.72, +1.41]` (12/13s) | `0.4340` *(worse)* |
| `ALL 2013–2025` (13s) | `longOut drop (0)` | +0.00 (0/13s) | −0.04 `[−0.11, +0.00]` (0/13s) | `0.4400` *(worse)* |
| `ALL 2013–2025` (13s) | `m2 keep 0.3x` | +0.00 (0/13s) | +0.00 (0/13s) | `0.4445` |

### B. Pool A (outside `30/60/72/24`, `n = 39,528`)

| Split | Rule | Top-5 `Δ` vs `LIVE` `[90% CI]` | Top-10 `Δ` vs `LIVE` `[90% CI]` | Spearman `ρ` |
|---|---|---|---|---:|
| `EARLY 2013–2015` (3s) | `m1 ×0.5` | +3.36 `[+3.03, +3.70]` (3/3s) | +1.43 `[+0.38, +2.49]` (2/3s) | `0.5434 → 0.5579` |
| `DEV 2016–2021` (6s) | `m1 ×0.5` | +0.89 `[−0.02, +1.57]` (5/6s) | +1.36 `[+0.73, +1.93]` (6/6s) | `0.5155 → 0.5287` |
| `HO 2022–2025` (4s) | `m1 ×0.5` | +2.75 `[+1.95, +3.51]` (4/4s) | +1.66 `[+1.42, +1.92]` (4/4s) | `0.5194 → 0.5319` |
| **`ALL 2013–2025` (13s)** | **`m1 ×0.5`** | **+2.03** `[+1.34, +2.70]` (**12/13s**) | **+1.47** `[+1.01, +1.88]` (**12/13s**) | **`0.5231 → 0.5364`** |

Deep Pool (`36/80/96/32`, Top-10, `m1 ×0.5`): `DEV +1.11 [+0.72, +1.56] (6/6s)`, `HO +1.73 [+1.54, +1.94] (4/4s)`.

### C. Why `×0.5` (or `×0.3`) Beats `drop (0)`

Tier-dropping `missed == 1` to `-2e6` hurts Spearman below `LIVE` (`0.4430 → 0.4340` Unpriced, `0.5231 → 0.5195` Pool A) because `missed == 1` players still score `~5.1–5.6` pts over the next 4 weeks — far more than `missed >= 3` (`3.3–3.9`) or 0-snap backups (`~0`).
- **`×0.5`:** Matches empirical `missed == 1 / missed == 0` `tot_next4` retention (`0.49–0.57`) and keeps `missed == 1` above `missed >= 2`.
- **`×0.3`:** Essentially tied across all 13 seasons (`+1.91` vs `+1.87` Top-5, `+1.06` vs `+0.99` Top-10, Spearman `0.4551` vs `0.4546` Unpriced) and reuses the existing `0.3` constant in `N148`.
- **Both beat `LIVE` on every multiplier from `0.6` to `0.2`.** The curve is flat between `0.5` and `0.2`, so this is not a fragile spike.

### D. Within-Position Top-5 (Scale-Free, `ALL 2013–2025`, `m1 ×0.5` vs `LIVE`)

| Pool | QB | RB | WR | TE |
|---|---|---|---|---|
| **Unpriced Proxy** | `+0.48 [+0.17, +0.80]` (7/13s) | `+0.61 [+0.23, +1.00]` (10/13s) | `+0.98 [+0.66, +1.31]` (11/13s) | `+0.32 [+0.06, +0.58]` (8/13s) |
| **Pool A** | `+2.11 [+0.95, +3.21]` (11/13s) | `+1.37 [+0.88, +1.86]` (11/13s) | `+0.59 [−0.04, +1.23]` (9/13s) | `+0.36 [−0.00, +0.72]` (9/13s) |

All 8 position-by-pool point estimates across `2013–2025` are positive.

### E. Robustness Gates (`dynasty-model-gate`)

1. **Targeted whole-search null shuffle (`200` trials):** Shuffled `missed == 1` vs `missed == 0` labels within `(season, W, pos)` among non-`longOut`, non-`unsigned`, `missed <= 1` rows; re-ran the full 10-multiplier grid `{0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0}` on Top-10 and took the best multiplier each trial:
   - Unpriced `DEV`: real best `+1.04`, shuffle mean `+0.07`, max `+0.48` → **`p = 0.0050` (`1/201`)**
   - Unpriced `HO`: real best `+0.92`, shuffle mean `+0.01`, max `+0.50` → **`p = 0.0050` (`1/201`)**
   - Pool A `DEV`: real best `+1.36`, shuffle mean `+0.07`, max `+0.54` → **`p = 0.0050` (`1/201`)**
   - Pool A `HO`: real best `+1.66`, shuffle mean `+0.10`, max `+0.73` → **`p = 0.0050` (`1/201`)**
2. **Drop top 3 contributing players (`no3`, Top-10, `m1 ×0.5`):**
   - Unpriced `DEV`: drop `Tyler Higbee (+84.8), Antonio Gates (+68.5), Golden Tate (+64.5)` → **`+0.73 [+0.39, +1.05]` (5/6s)**
   - Unpriced `HO`: drop `Jake Browning (+82.7), Noah Gray (+68.2), Colston Loveland (+61.2)` → **`+0.49 [+0.05, +0.97]` (3/4s)**
   - Pool A `DEV`: drop `Corey Davis (+79.6), Josh Doctson (+72.4), Denzel Mims (+70.4)` → **`+1.31 [+0.77, +1.83]` (6/6s)**
   - Pool A `HO`: drop `Noah Brown (+111.9), Chris Godwin Jr. (+109.1), Jake Browning (+77.1)` → **`+1.59 [+1.47, +1.72]` (4/4s)**
3. **Week split (`m1 ×0.5`, Top-10):**
   - Unpriced: `W4–8` DEV `+0.13` (5/6s) / HO `+0.48` (3/4s); `W9–13` DEV **`+1.81 [+1.01, +2.68]` (6/6s)** / HO **`+1.29 [+0.71, +1.94]` (4/4s)**
   - Pool A: `W4–8` DEV `+0.75 [+0.03, +1.51]` (3/6s) / HO `+0.78 [+0.19, +1.36]` (3/4s); `W9–13` DEV **`+1.98 [+1.39, +2.52]` (6/6s)** / HO **`+2.54 [+1.63, +3.33]` (4/4s)**
4. **Season-by-season (`m1 ×0.5` minus `LIVE`, Unpriced Proxy):**
   - Positive `dT5` in **all 13** years (`2013` `+1.68`, `2014` `+1.93`, `2015` `+1.88`, `2016` `+1.27`, `2017` `+1.02`, `2018` `+1.50`, `2019` `+0.88`, `2020` `+2.37`, `2021` `+2.32`, `2022` `+1.66`, `2023` `+1.15`, `2024` `+3.05`, `2025` `+3.67`).
   - Positive `dT10` in **12 of 13** years (only negative: `2020` `−0.11`).
   - Positive `dRho` in **all 13** years (range `+0.0029` to `+0.0192`).
   - Pool A: positive `dT5` in 12/13 (only `2020` `−1.64`), positive `dT10` in 12/13 (only `2013` `−0.59`), positive `dRho` in 13/13.
5. **Non-degenerate assertion (`CLAUDE.md` Rule 4):** `assert moved > 0` passed for every candidate variant in `r61_all13.py`.
6. **Also checked `longOut` tier-drop (`est = 0` for `IR/PUP/NFI/SUS`):** Failed (`EARLY` Top-10 `−0.16`, `0/3s`, `ALL` Spearman `0.4430 → 0.4400`). Keep `longOut` at `×0.3` in the upper tier.

---

## 4. Other `N148` Items (Explicitly Scoped — What Was *Not* Tested)

`NUMBERS.md R61` lists several items that **cannot** be graded cleanly from `data/stats` + `ros` + `inj` alone:
- `×1.25` weak-position need (requires league rosters)
- `×1.15` RB1 handcuff (requires user's starting RBs; note `N150` trigger tests showed `age >= 26.5` reversed on holdout and `RB1 missed` was flat on DEV / strong on HO)
- `TAKE_OLD_AGE` `×0.4` rebuilder penalty (requires historical 2-yr dynasty values; KTC starts in 2020)
- `"Starts for you"` vs plain redraft value (requires historical FantasyCalc `rdv` + Sleeper projections + user rosters)
- `"30d riser"` chip `+15% on 300+` (display chip, requires historical market values)

---

## 5. Proposed Minimal Change (for January, Not Before Week 18)

In `index.html` line 9642 (unpriced `est` branch only — **does not touch `p.rdv > 0` players**, `lineupFit`, `longOut`, or `stale`):

```js
// Before:
const est = live && !hasR && estOf && !stale ? estOf(p.id) : 0;
// After (×0.5 chosen, or ×0.3 to reuse N148's existing constant; avoid double-penalty with `out`):
const est = live && !hasR && estOf && !stale ? estOf(p.id) * (missed === 1 && !out ? 0.5 : 1) : 0;
```

- Document the new `×0.5` (or reused `×0.3`) inline and in `NUMBERS.md` `N148` / `R61` in the same commit (`CLAUDE.md` Rule 6).
- Note: also consider whether `ACT_0snp` (active special-teamers) should get distinct chip wording later, since `renderScout` currently only shows `Missed last N team games` when `stale` (`missed >= 2`).

---

## 6. Where I'd Look Hardest for My Own Error

1. **No historical FantasyCalc `rdv` / `rate[pos]`:** Cross-position Top-5/Top-10 rankings weight QB/RB/WR/TE on raw `est_html` (`xFP/G × g/(g+1)`), whereas `index.html` multiplies by `rate[pos]`. Within-position Top-5 removes `rate[pos]` and is positive at all 4 positions in both pools (`ALL 2013–2025`), protecting the directional conclusion, though exact cross-position deltas in a live Superflex/1QB league will differ.
2. **Untested on `p.rdv > 0` players:** FantasyCalc-priced players are intentionally excluded from the proposed change because historical `rdv` isn't available and market values already react partially to scratches/injuries.
3. **`data/stats` `ACT_0snp` vs `index.html` `usageMap()`:** `64.0%` of `missed == 1` is `ACT_0snp` (active on roster, 0 offensive snaps). That matches `index.html` L8823 verbatim — real signal (`21.5%` 0g rate vs `12.2%`, `−2.8` to `−3.0` pts), NOT a bug — **but** verify `usageMap()` behaves identically on live `2026` Tuesday files (specifically that `snp` isn't delayed/0 on Tuesday builds; `check_games.py` `MIN_SNAPS = 25` guards this).
4. **No `2026` holdout check was run:** `2026` was deliberately kept untouched. In January (after Week 18), `2026` Weeks `4–14` can serve as a one-shot final veto (`k = 1`, `×0.5` frozen before opening `2026`).
5. **Legacy `2013–2015` `ros` codes (`TRD`/`TRC`/`TRT`):** Treated as non-`longOut` (`15 + 14` rows out of `644` in Pool A `EARLY`). That can't explain `2016–2025`, where `longOut` is cleanly coded and only `3.7%–4.8%` of `missed == 1`.
6. **`×0.5` vs `×0.3`:** Essentially tied on the data (`+1.87` vs `+1.91` Top-5). `×0.5` matches empirical `tot_next4` retention (`~0.50–0.57`), while `×0.3` reuses `N148`'s existing constant.
