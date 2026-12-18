#!/usr/bin/env python3
"""Stage 3 range lab, step 2 (shadow; PLAN.md): P20 / P50 / P80 weekly ranges, walk-forward, scored 2022-2026.
Reads build_panel.py's proj_raw/range_panel.csv.gz; writes only OUT_DIR.
usage: python3 -I run_range_lab.py PROJ_RAW OUT_DIR
"""
import os, sys, warnings
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
warnings.filterwarnings("ignore")
RAW, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(31)
QS = [0.2, 0.5, 0.8]; TEST = [2022, 2023, 2024, 2025, 2026]; NB = 3000; K_BONF = 3; TOL = 0.03; WIN = 4   # PLAN "Hand-set numbers"
HGB = dict(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40, l2_regularization=5.0, random_state=42)   # pl_base.py's settings
POS = ["QB", "RB", "WR", "TE", "K", "DST"]; PLAYERS = POS[:4]
FLAGS = ["rain_heavy", "wind_20p", "cold_le20"]
PX = ["proj", "isQB", "isRB", "isWR", "snap_l4", "targets_l4", "carries_l4", "xfp_l4", "ppr_sd", "games_played_std", "td_dep", "implied", "spread", "total"]
KX = ["proj", "implied", "opp_implied", "spread", "total", "indoor"]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

A = pd.read_csv(os.path.join(RAW, "range_panel.csv.gz"))
for p in ["QB", "RB", "WR"]: A["is" + p] = (A.pos == p).astype(float)
A = A.reset_index(drop=True)
MODELS = ["flat", "scaled", "qgbm", "qgbm_nowx"]
PRED = {m: np.full((len(A), 3), np.nan) for m in MODELS}

def flat(tr, te):
    t = tr[tr.proj > 0]; r = t.y / t.proj
    return np.outer(te.proj.values, [r.quantile(q) for q in QS])
def scaled(tr, te):
    s = np.sqrt(tr.proj + 1); z = (tr.y - tr.proj) / s
    return te.proj.values[:, None] + np.sqrt(te.proj.values + 1)[:, None] * np.array([z.quantile(q) for q in QS])[None, :]
def qgbm(tr, te, X):
    out = np.zeros((len(te), 3))
    for j, q in enumerate(QS):
        h = HistGradientBoostingRegressor(loss="quantile", quantile=q, **HGB).fit(tr[X], tr.y); out[:, j] = h.predict(te[X])
    return out

for S in TEST:
    for grp, X in (("players", PX), ("K", KX), ("DST", KX)):
        pos = PLAYERS if grp == "players" else [grp]
        first = 2021 if grp == "players" else A[A.pos == grp].season.min()
        tr = A[A.pos.isin(pos) & A.season.between(first, S - 1)]; te_all = A[A.pos.isin(pos) & (A.season == S)]
        for p in pos:   # flat / scaled are per position; qgbm pools the players
            m = (tr.pos == p); te = te_all[te_all.pos == p]
            PRED["flat"][te.index] = flat(tr[m], te); PRED["scaled"][te.index] = scaled(tr[m], te)
        PRED["qgbm"][te_all.index] = qgbm(tr, te_all, X + FLAGS); PRED["qgbm_nowx"][te_all.index] = qgbm(tr, te_all, X)
for m in MODELS:
    P = np.sort(PRED[m], axis=1); floor = (A.pos != "DST").values[:, None]
    PRED[m] = np.where(floor, np.maximum(P, 0), P)

T = A[A.season.isin(TEST)].copy(); idx = T.index.values; y = T.y.values
def pin(P):   # pinball loss per row at each quantile, and their mean
    L = np.stack([np.maximum(q * (y - P[:, j]), (q - 1) * (y - P[:, j])) for j, q in enumerate(QS)], 1); return L, L.mean(1)
LOSS = {m: pin(PRED[m][idx]) for m in MODELS}
wk = (T.season * 100 + T.week).values

say(f"# Stage 3 range lab, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md)")
say(f"population: build_panel.py rows, regular season; scored {TEST[0]}-{TEST[-1]} walk-forward (2026 through its latest graded week). "
    f"Players: pl_base.py projection (ours, not the Sleeper blend), PPR; fit on residuals from 2021. K / D/ST: kdst_log.ours() weeks 3+, standard scoring; fit from "
    f"{int(A[A.pos == 'K'].season.min())}. Weather: historical forecast flags (2021 W17 on).")
say("scored rows: " + ", ".join(f"{p} {int((T.pos == p).sum())}" for p in POS) + f" · season-weeks {len(set(wk))}")
say(f"weather flags on among scored rows: " + ", ".join(f"{f} {int((T[f] == 1).sum())}" for f in FLAGS))
say("\n## Non-degenerate check: rows where P20 or P80 differs from flat by > 0.1 point")
F = PRED["flat"][idx]
for m in MODELS[1:]:
    Pm = PRED[m][idx]; say(f"  {m}: {int(((np.abs(Pm[:, 0] - F[:, 0]) > 0.1) | (np.abs(Pm[:, 2] - F[:, 2]) > 0.1)).sum())} of {len(idx)}")
Pa, Pb = PRED["qgbm"][idx], PRED["qgbm_nowx"][idx]


def cov(P, m):
    return (y[m] < P[m, 0]).mean(), ((y[m] >= P[m, 0]) & (y[m] <= P[m, 2])).mean(), (y[m] > P[m, 2]).mean()
def boot(d, m):
    W_ = pd.DataFrame(dict(w=wk[m], d=d[m])).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); b = s[ix].sum(1) / c[ix].sum(1)
    a = 0.10 / K_BONF; return b.mean(), np.percentile(b, 100 * a / 2), np.percentile(b, 100 * (1 - a / 2))

say(f"  qgbm vs qgbm_nowx: {int(((np.abs(Pa - Pb) > 0.1).any(1)).sum())} rows move > 0.1 (most of it is the refit itself: different inputs, different trees)")
wxm = (T[FLAGS] == 1).any(axis=1).values
for p in POS:
    m = wxm & (T.pos == p).values
    if m.sum(): say(f"  weather-flagged {p} rows: {int(m.sum())}, mean pinball qgbm {pin(Pa)[1][m].mean():.3f} vs qgbm_nowx {pin(Pb)[1][m].mean():.3f}, "
                    f"median P20 {np.median(Pa[m,0]):.1f} vs {np.median(Pb[m,0]):.1f}")
say("\n## Coverage (below P20 / inside / above P80, target 20 / 60 / 20) and mean pinball loss (avg of 0.2, 0.5, 0.8)")
say(f"Pass: pinball range (90%, Bonferroni k={K_BONF}) below 0 vs flat, lower in >= {WIN} of 5 seasons, each tail within {int(TOL*100)} points of 20%.")
say("Δ = full-sample point difference vs flat; [lo, hi] = bootstrap range; bootstrap mean printed apart.\n")
say(f"{'pos':4} {'model':10} {'below':>6} {'inside':>7} {'above':>6} {'pinball':>8} {'P20':>6} {'P50':>6} {'P80':>6} {'Δ':>7} {'boot mean':>9} {'range':>18} {'seasons':>7} {'pass':>5}")
RES = {}
for p in POS + ["ALL"]:
    m = np.ones(len(T), bool) if p == "ALL" else (T.pos == p).values
    for mod in MODELS:
        L, Lm = LOSS[mod]; b, a_, c_ = cov(PRED[mod][idx], m)
        row = f"{p:4} {mod:10} {b:6.1%} {a_:7.1%} {c_:6.1%} {Lm[m].mean():8.4f} {L[m,0].mean():6.3f} {L[m,1].mean():6.3f} {L[m,2].mean():6.3f}"
        if mod != "flat":
            d = Lm - LOSS["flat"][1]; bm, lo, hi = boot(d, m)
            ss = pd.Series(d[m]).groupby(T.season.values[m]).mean(); won = int((ss < 0).sum())
            ok = hi < 0 and won >= WIN and abs(b - 0.2) <= TOL and abs(c_ - 0.2) <= TOL
            RES[(p, mod)] = ok
            row += f" {d[m].mean():+7.4f} {bm:+9.4f} [{lo:+.4f},{hi:+.4f}] {won:>5}/5 {'PASS' if ok else 'no':>5}"
        say(row)
    say()

say("## Conditional coverage: below P20 / above P80 by projection third within position (scored rows)")
T["third"] = T.groupby("pos").proj.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=["low", "mid", "high"]))
for p in POS:
    parts = []
    for mod in ["flat", "scaled", "qgbm"]:
        P = PRED[mod][idx]; cells = []
        for t3 in ["low", "mid", "high"]:
            m = ((T.pos == p) & (T.third == t3)).values; cells.append(f"{(y[m] < P[m,0]).mean():.0%}/{(y[m] > P[m,2]).mean():.0%}")
        parts.append(f"{mod} " + " ".join(cells))
    say(f"  {p:4} (low mid high)  " + " | ".join(parts))

say("\n## By season: mean pinball, flat vs qgbm, and qgbm's tails (below / above)")
for p in POS:
    cells = []
    for S in TEST:
        m = ((T.pos == p) & (T.season == S)).values; P = PRED["qgbm"][idx]
        cells.append(f"{S}: {LOSS['flat'][1][m].mean():.3f}/{LOSS['qgbm'][1][m].mean():.3f} ({(y[m] < P[m,0]).mean():.0%}/{(y[m] > P[m,2]).mean():.0%})")
    say(f"  {p:4} " + " · ".join(cells))

say("\n## Typical bar widths (median P80 − P20, scored rows) and median P50 − projection")
for p in POS:
    m = (T.pos == p).values
    say(f"  {p:4} " + " · ".join(f"{mod} {np.median(PRED[mod][idx][m,2] - PRED[mod][idx][m,0]):.1f} ({np.median(PRED[mod][idx][m,1] - T.proj.values[m]):+.1f})" for mod in MODELS))
say("\npassed: " + (", ".join(f"{p} {mod}" for (p, mod), ok in RES.items() if ok) or "none"))
open(os.path.join(OUT, "range_lab_out.txt"), "w").write("\n".join(lines) + "\n")
print(f"\nwrote {OUT}/range_lab_out.txt")
