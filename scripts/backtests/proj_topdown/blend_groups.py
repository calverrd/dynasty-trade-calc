"""Re-run of Fable's projections lab (Dec 10 2026) core result on our own build: the betting-line ("top-down") step on
the BLENDED number, run (RB) / pass (QB WR TE) groups, half strength, walk-forward 2022-2025.
Inputs: train.pkl / F.pkl from build_proj.py with the lab save hook and FIRST_TRAIN = 2020 (Fable's frame started 2014,
so its features carry a longer history; expect close, not identical, numbers), data/archive/sleeper-proj-*.csv.gz.
Usage: python3 blend_groups.py train.pkl F.pkl RAW_DIR REPO   (patch 112; graded live as top_down_blend_test in scorecard.py)"""
import sys, glob, pickle, warnings, numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
TP, FP, RAW, REPO = sys.argv[1:5]
X = pd.read_pickle(TP).copy(); F = pickle.load(open(FP, "rb"))
POS = ["QB", "RB", "WR", "TE"]; W = {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}; TIERS = {"QB": (8, 16), "RB": (15, 36), "WR": (20, 48), "TE": (6, 16)}
X = X[X.position.isin(POS) & X.season.between(2020, 2025)].copy()
ids = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False)[["gsis_id", "sleeper_id"]].dropna()
ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids = ids.dropna()
g2s = dict(zip(ids.gsis_id.astype(str), ids.sleeper_id.astype(int).astype(str)))
X["sid"] = X.player_id.astype(str).map(g2s)
A = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4])) for f in sorted(glob.glob(f"{REPO}/data/archive/sleeper-proj-*.csv.gz"))])
A = A[A.pos.isin(POS)].rename(columns={"sleeper_id": "sid"}); A["team"] = A.team.replace({"LAR": "LA"})
X = X.reset_index(drop=True).merge(A[["season", "week", "sid", "pts_ppr"]].drop_duplicates(["season", "week", "sid"]).rename(columns={"pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")

# walk-forward "live" ours: the build_proj recipe (ridge + boosting 50/50 by position, TE on all positions), trained 2020..S-1
ISP = ["isQB", "isRB", "isWR"]
for p in ("QB", "RB", "WR"):
    X[f"is{p}"] = (X.position == p).astype(float)
live = pd.Series(np.nan, X.index)
for S in (2022, 2023, 2024, 2025):
    tra = X[X.season < S]
    for p in POS:
        te = X[(X.season == S) & (X.position == p)]
        tr, fe = (tra, F + ISP) if p == "TE" else (tra[tra.position == p], F)
        r = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=50.0)).fit(tr[fe], tr.ppr)
        h = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40, l2_regularization=5.0, random_state=42).fit(tr[fe], tr.ppr)
        live[te.index] = 0.5 * r.predict(te[fe]) + 0.5 * h.predict(te[fe])
live = live.clip(lower=0)
w = X.position.map(W)
bl = X.sl + w * (live - X.sl)
full = bl.where(X.sl.notna(), live)                        # the page: blend, ours alone where Sleeper has none

# team / group sums, walk-forward targets a + b x implied + c x spread (fit 2020..S-1 on actual PPR of the group)
X["grp"] = np.where(X.position == "RB", "run", "pass"); key = ["season", "week", "team", "grp"]
played = set(zip(X.season, X.week, X.sid))
A["ph"] = [(s, wk, i) not in played for s, wk, i in zip(A.season, A.week, A.sid)]; A["grp"] = np.where(A.pos == "RB", "run", "pass")
ph = A[A.ph].groupby(key).pts_ppr.sum().rename("ph_sum").reset_index()


def step(fin, k=None, sl_only=False):
    df = X[key + ["ppr", "implied_team_total", "team_spread"]].assign(p=fin)
    T = df.groupby(key).agg(act=("ppr", "sum"), imp=("implied_team_total", "first"), spr=("team_spread", "first"), sp=("p", "sum")).reset_index()
    T = T.merge(ph, on=key, how="left").fillna({"ph_sum": 0}); T["tgt"] = np.nan; T["k"] = np.nan; coefs = {}
    for S in (2022, 2023, 2024, 2025):
        for g in ("run", "pass"):
            tr = T[(T.season < S) & (T.season >= 2020) & (T.grp == g)]; te = T[(T.season == S) & (T.grp == g)]
            c = np.linalg.lstsq(np.c_[np.ones(len(tr)), tr[["imp", "spr"]].values], tr.act.values, rcond=None)[0]; coefs[(S, g)] = c.round(3).tolist()
            T.loc[te.index, "tgt"] = np.c_[np.ones(len(te)), te[["imp", "spr"]].values] @ c
            kk = T[T.season.between(2022, 2025) & (T.season != S) & (T.grp == g)]
            T.loc[te.index, "k"] = float(np.median(kk.sp / (kk.sp + kk.ph_sum)))
    d = df.reset_index().merge(T[key + ["tgt", "sp", "ph_sum", "k"]], on=key, how="left").set_index("index")
    lab = fin * (d.tgt / d.sp) ** 0.5
    fix = fin * (d.tgt / ((d.sp + d.ph_sum) * d.k)) ** 0.5
    return lab, fix, T, coefs


B = X[X.sl.notna() & live.notna() & X.season.between(2022, 2025)]


def grade(name, p, base):
    e = (B.ppr - p[B.index]).abs(); e0 = (B.ppr - base[B.index]).abs()
    by = (e - e0).groupby(B.season).mean()
    pos = " ".join(f"{q} {(e - e0)[B.position == q].mean():+.3f}" for q in POS)
    ss = []
    for (s, wk, q), g in B.groupby(["season", "week", "position"]):
        lo, hi = TIERS[q]; t = g.sort_values("sl", ascending=False).iloc[lo - 1:hi]
        y = t.ppr.to_numpy(); v = p[t.index].to_numpy(); iu = np.triu_indices(len(t), 1)
        dy = (y[:, None] - y[None, :])[iu]; dv = (v[:, None] - v[None, :])[iu]; ok = (dy != 0) & (dv != 0); ss.append((((dy > 0) == (dv > 0))[ok]).astype(float))
    ss = np.concatenate(ss).mean()
    st = B[B.sl >= 8]
    print(f"{name:58s} miss {e.mean():.3f} ({e.mean() - e0.mean():+.3f}, {int((by < 0).sum())}/4 seasons) bias {(p[B.index] - B.ppr).mean():+.2f} | {pos} | start/sit {ss * 100:.2f}% | Sleeper 8+ {(st.ppr - p[st.index]).abs().mean():.3f}")


print(f"rows graded (2022-2025, Sleeper projected and played): {len(B)}")
grade("Sleeper alone", X.sl, bl)
grade("ours alone (walk-forward)", live, bl)
grade("shipped blend (yardstick)", bl, bl)
lab, fix, T, coefs = step(full)
grade("top-down on the blend, sum over players who played (lab)", lab, bl)
grade("top-down on the blend, live-style sum corrected by k", fix, bl)
print("  walk-forward targets [a, b implied, c spread]:", coefs)
T22 = T[T.season.between(2022, 2025)]
print("  played share of the live-style sum (median, run / pass):", round(float(np.median((T22.sp / (T22.sp + T22.ph_sum))[T22.grp == "run"])), 3), round(float(np.median((T22.sp / (T22.sp + T22.ph_sum))[T22.grp == "pass"])), 3))
lab_s, fix_s, _, _ = step(X.sl.where(X.sl.notna(), live))
grade("check: same step on Sleeper alone (live-style, k)", fix_s, X.sl)
