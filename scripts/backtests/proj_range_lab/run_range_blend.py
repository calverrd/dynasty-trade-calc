#!/usr/bin/env python3
"""Stage 3 range lab, blend-centred rerun (shadow; PLAN.md "Correction after the run"): ranges around the number the page
shows. Players: the blend (build_panel.py proj_blend), scored 2022-2025 (the Sleeper archive's seasons). K / D/ST: the
site shows ours() for those (build_proj.py blends QB-TE only), so they keep that centre, rescored on 2022-2025.
Range models are fit exactly as run_range_lab.py does (walk-forward, on residuals around ours, weather left out), then
put on the blend two ways:
  qgbm_shift  blend + (qgbm's P_q - ours): the model's offsets moved onto the shown number
  qgbm_swap   qgbm with its projection input set to the blend
flat / scaled use the blend as their projection. Scored like run_range_lab.py (PLAN "Scoring").
usage: python3 -I run_range_blend.py PROJ_RAW OUT_DIR
"""
import os, sys, warnings
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
warnings.filterwarnings("ignore")
RAW, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(37)
QS = [0.2, 0.5, 0.8]; TEST = [2022, 2023, 2024, 2025]; NB = 3000; K_BONF = 3; TOL = 0.03; WIN = 3   # PLAN numbers; seasons won 3 of 4 (Stage 1's two-thirds, rounded up)
HGB = dict(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40, l2_regularization=5.0, random_state=42)   # pl_base.py's settings
POS = ["QB", "RB", "WR", "TE", "K", "DST"]; PLAYERS = POS[:4]
PX = ["proj", "isQB", "isRB", "isWR", "snap_l4", "targets_l4", "carries_l4", "xfp_l4", "ppr_sd", "games_played_std", "td_dep", "implied", "spread", "total"]
KX = ["proj", "implied", "opp_implied", "spread", "total", "indoor"]
MODELS = ["flat", "scaled", "qgbm_shift", "qgbm_swap"]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

A = pd.read_csv(os.path.join(RAW, "range_panel.csv.gz"))
for p in ["QB", "RB", "WR"]: A["is" + p] = (A.pos == p).astype(float)
A["c"] = np.where(A.pos.isin(PLAYERS), A.proj_blend, A.proj)   # the shown number
PRED = {m: np.full((len(A), 3), np.nan) for m in MODELS}
for S in TEST:
    for grp, X in (("players", PX), ("K", KX), ("DST", KX)):
        pos = PLAYERS if grp == "players" else [grp]
        first = 2021 if grp == "players" else A[A.pos == grp].season.min()
        tr = A[A.pos.isin(pos) & A.season.between(first, S - 1)]; te = A[A.pos.isin(pos) & (A.season == S)]
        for p in pos:
            t = tr[(tr.pos == p) & (tr.proj > 0)]; r = np.array([(t.y / t.proj).quantile(q) for q in QS])
            z = (tr[tr.pos == p].y - tr[tr.pos == p].proj) / np.sqrt(tr[tr.pos == p].proj + 1); z = np.array([z.quantile(q) for q in QS])
            e = te[te.pos == p]; c = e.c.values[:, None]
            PRED["flat"][e.index] = c * r; PRED["scaled"][e.index] = c + np.sqrt(c + 1) * z
        sw = te[X].copy(); sw["proj"] = te.c
        for j, q in enumerate(QS):
            h = HistGradientBoostingRegressor(loss="quantile", quantile=q, **HGB).fit(tr[X], tr.y)
            PRED["qgbm_shift"][te.index, j] = te.c.values + (h.predict(te[X]) - te.proj.values); PRED["qgbm_swap"][te.index, j] = h.predict(sw)
for m in MODELS:
    P = np.sort(PRED[m], axis=1); PRED[m] = np.where((A.pos != "DST").values[:, None], np.maximum(P, 0), P)

T = A[A.season.isin(TEST)].copy(); idx = T.index.values; y = T.y.values; wk = (T.season * 100 + T.week).values
def pin(P):
    L = np.stack([np.maximum(q * (y - P[:, j]), (q - 1) * (y - P[:, j])) for j, q in enumerate(QS)], 1); return L, L.mean(1)
LOSS = {m: pin(PRED[m][idx]) for m in MODELS}
def boot(d, m):
    W_ = pd.DataFrame(dict(w=wk[m], d=d[m])).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); b = s[ix].sum(1) / c[ix].sum(1); a = 0.10 / K_BONF
    return b.mean(), np.percentile(b, 100 * a / 2), np.percentile(b, 100 * (1 - a / 2))

say(f"# Stage 3 range lab, blend-centred rerun, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md)")
say(f"population: build_panel.py rows, regular season, scored {TEST[0]}-{TEST[-1]} walk-forward. Centre: players = the page's blend (Sleeper archived "
    "projection + BLEND x (ours - Sleeper), ours where Sleeper has none); K / D/ST = ours() (the site's K / D/ST number), weeks 3+. Range models fit on "
    "residuals around ours (players from 2021, K / D/ST from 1999); no weather inputs.")
pl = T.pos.isin(PLAYERS)
say("scored rows: " + ", ".join(f"{p} {int((T.pos == p).sum())}" for p in POS) + f" · season-weeks {len(set(wk))} · player rows with a Sleeper projection {T[pl].sl.notna().mean():.1%}")
m8 = pl & T.sl.notna()
say(f"archive check: MAE on player rows Sleeper projected (the population blend_groups.py grades, 4.586 there): blend {np.abs(T[m8].y - T[m8].proj_blend).mean():.3f}, "
    f"ours {np.abs(T[m8].y - T[m8].proj).mean():.3f}, Sleeper {np.abs(T[m8].y - T[m8].sl).mean():.3f} ({int(m8.sum())} rows)")
say("\n## Non-degenerate check: rows where P20 or P80 differs from flat by > 0.1 point")
F = PRED["flat"][idx]
for m in MODELS[1:]:
    Pm = PRED[m][idx]; say(f"  {m}: {int(((np.abs(Pm[:, 0] - F[:, 0]) > 0.1) | (np.abs(Pm[:, 2] - F[:, 2]) > 0.1)).sum())} of {len(idx)}")
say("\n## Coverage (below P20 / inside / above P80, target 20 / 60 / 20) and mean pinball loss")
say(f"Pass: range (90%, Bonferroni k={K_BONF}) below 0 vs flat, lower in >= {WIN} of 4 seasons, each tail within {int(TOL*100)} points of 20%. "
    "Δ = full-sample point difference; boot mean printed apart.\n")
say(f"{'pos':4} {'model':10} {'below':>6} {'inside':>7} {'above':>6} {'pinball':>8} {'Δ':>7} {'boot mean':>9} {'range':>18} {'seasons':>7} {'pass':>5}")
RES = {}
for p in POS + ["ALL"]:
    m = np.ones(len(T), bool) if p == "ALL" else (T.pos == p).values
    for mod in MODELS:
        P = PRED[mod][idx]; b, a_, c_ = (y[m] < P[m, 0]).mean(), ((y[m] >= P[m, 0]) & (y[m] <= P[m, 2])).mean(), (y[m] > P[m, 2]).mean()
        row = f"{p:4} {mod:10} {b:6.1%} {a_:7.1%} {c_:6.1%} {LOSS[mod][1][m].mean():8.4f}"
        if mod != "flat":
            d = LOSS[mod][1] - LOSS["flat"][1]; bm, lo, hi = boot(d, m); won = int((pd.Series(d[m]).groupby(T.season.values[m]).mean() < 0).sum())
            ok = hi < 0 and won >= WIN and abs(b - 0.2) <= TOL and abs(c_ - 0.2) <= TOL; RES[(p, mod)] = ok
            row += f" {d[m].mean():+7.4f} {bm:+9.4f} [{lo:+.4f},{hi:+.4f}] {won:>5}/4 {'PASS' if ok else 'no':>5}"
        say(row)
    say()
say("## Conditional coverage: below P20 / above P80 by thirds of the shown number within position")
T["third"] = T.groupby("pos").c.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=["low", "mid", "high"]))
for p in POS:
    parts = []
    for mod in MODELS:
        P = PRED[mod][idx]; cells = []
        for t3 in ["low", "mid", "high"]:
            m = ((T.pos == p) & (T.third == t3)).values; cells.append(f"{(y[m] < P[m,0]).mean():.0%}/{(y[m] > P[m,2]).mean():.0%}")
        parts.append(f"{mod} " + " ".join(cells))
    say(f"  {p:4} (low mid high)  " + " | ".join(parts))
say("\n## QB upper tail: share above P80 by season (by third: the table above)")
q = (T.pos == "QB").values
for mod in MODELS:
    P = PRED[mod][idx]
    say(f"  {mod:10} " + " · ".join(f"{S} {(y[q & (T.season.values == S)] > P[q & (T.season.values == S), 2]).mean():.0%}" for S in TEST))
say("\n## Median P80 − P20 and median P50 − shown number")
for p in POS:
    m = (T.pos == p).values
    say(f"  {p:4} " + " · ".join(f"{mod} {np.median(PRED[mod][idx][m,2] - PRED[mod][idx][m,0]):.1f} ({np.median(PRED[mod][idx][m,1] - T.c.values[m]):+.1f})" for mod in MODELS))
say("\n## Ties with the bar ends (D/ST and K score in whole or near-whole points): share of rows exactly on P20 or P80")
for p in ["K", "DST"]:
    m = (T.pos == p).values; P = PRED["qgbm_shift"][idx]; say(f"  {p}: {np.mean(np.isclose(y[m], P[m,0]) | np.isclose(y[m], P[m,2])):.1%}")
say("\npassed: " + (", ".join(f"{p} {mod}" for (p, mod), ok in RES.items() if ok) or "none"))
open(os.path.join(OUT, "range_blend_out.txt"), "w").write("\n".join(lines) + "\n")
print(f"\nwrote {OUT}/range_blend_out.txt")
