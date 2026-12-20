#!/usr/bin/env python3
"""TE weekly model trained on TEs only (PLAN.md, filed and pushed before this run). Built on swarm/proj-lab
proj_ablation_lab/run_ablations.py (copy: _run_ablations_ref.py), exec'd up to its run loop, so the frame, lags, fit and
the C_comp_split recipe (the live TE recipe, N128) are that lab's code. Run from a frame folder.
usage: run_te_own.py PL_BASE REPO PBP_DIR SLEEPER_PKL OUT_DIR"""
import os, sys, time, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
PLB, REPO, PBPD, SLP, OUTD = sys.argv[1:6]; os.makedirs(OUTD, exist_ok=True)
os.environ["PL_SEASONS"] = ",".join(str(s) for s in range(2018, 2027))   # PLAN: primary 2018-2021, replication 2022-2026
src = open(os.path.join(HERE, "_run_ablations_ref.py")).read().split("\ndef run(feats, over, split):")[0]
sys.argv = ["x", PLB, REPO, PBPD, "/tmp/te_own_unused"]
exec(compile(src, "run_ablations.py", "exec"))
lines.clear(); MY = OUTD
TE_W = 3.0       # PLAN variant c: TE rows weighted 3x in the pooled fit (hand-set; no source)
SS_TOL, BIAS_TOL, K = 0.005, 0.25, 3   # PLAN pass rule 2 (0.5 pt start/sit) and 3 (bias within 0.25 PPR); Bonferroni k
FEATS = F0 + [f"{c}_{h}" for c in ("c_rec", "c_rush", "c_rest") for h in ("4", "std")]   # C_comp_split's inputs
def run_te(own, split, w=None):
    pred = pd.Series(np.nan, D.index)
    for S in SEASONS:
        tr_all = D[D.season < S]; te = D[(D.season == S) & (D.position == "TE")]
        if own: tr, fe = tr_all[tr_all.position == "TE"], FEATS
        else: tr, fe = tr_all, FEATS + ISP
        if own: assert (tr.position == "TE").all(), "TE-only purity"
        sw = np.where(tr.position == "TE", w, 1.0) if w else None
        ys = SPLIT["TE"] if split else ["ppr"]; tot = 0
        for yc in ys:
            a, b = fit(tr, te, fe, y=yc, sw=sw); tot = tot + 0.5 * a + 0.5 * b
        pred[te.index] = tot
    return pred.clip(lower=0)
# ---- self-test (rule 4): a planted +50 WR row moves pooled TE predictions but not TE-only ones (one season, fast)
S0_ = SEASONS[-1]; keep = D.copy()
def one(own):
    tr_all = D[D.season < S0_]; te = D[(D.season == S0_) & (D.position == "TE")].head(300)
    tr, fe = (tr_all[tr_all.position == "TE"], FEATS) if own else (tr_all, FEATS + ISP); a, b = fit(tr, te, fe, y="c_rec"); return 0.5 * a + 0.5 * b
o0, p0 = one(True), one(False)
i = D[(D.position == "WR") & (D.season < S0_)].index[:200]; D.loc[i, "c_rec"] += 50
o1, p1 = one(True), one(False); D = keep
assert np.allclose(o0, o1), "injection: a WR row moved the TE-only fit"; assert np.abs(p1 - p0).max() > 0.01, "injection: planted WR rows didn't move the pooled fit"
say(f"self-tests: TE-only training holds only TE rows; planted WR rows move the pooled fit (max {np.abs(p1 - p0).max():.2f}) and not the TE-only fit — passed")
VARS = {"base (live: split, every position)": (False, True, None), "a) split, TEs only": (True, True, None),
        "b) no split, TEs only": (True, False, None), f"c) split, every position, TE rows x{TE_W:g}": (False, True, TE_W)}
P = {}
for nm, args in VARS.items(): t0 = time.time(); P[nm] = run_te(*args); say(f"ran {nm} ({time.time() - t0:.0f}s)")
T = D[D.season.isin(SEASONS) & (D.position == "TE")].copy()
for nm in VARS: T[nm] = P[nm][T.index].values
nb = list(VARS)[0]
rep = T[T.season >= 2022]; say(f"\nbase check: live recipe TE MAE 2022-2026 {np.abs(rep.ppr - rep[nb]).mean():.4f} vs proj_ablation_lab C_comp_split 3.6961 (recorded); frame from {int(D.season.min())}")
SL = pd.read_pickle(SLP); SL = SL[SL.position == "TE"][["player_id", "season", "week", "sl"]].drop_duplicates(["player_id", "season", "week"])
T = T.merge(SL, on=["player_id", "season", "week"], how="left")
for nm in VARS[1:] if False else list(VARS)[1:]:
    moved = (np.abs(T[nm] - T[nb]) > 0.1).mean(); assert moved >= 0.01, f"degenerate: {nm} moved {moved:.1%}"
def ss(G, col):
    rk = G.sl if G.sl.notna().mean() > 0.5 else G[nb]   # PLAN: tiers by Sleeper where it exists, else the base's projection
    t = G.assign(r=rk).sort_values("r", ascending=False).iloc[5:16]; y = t.ppr.values; q = t[col].values
    iu = np.triu_indices(len(t), 1); dy = (y[:, None] - y[None, :])[iu]; dq = (q[:, None] - q[None, :])[iu]; ok = (dy != 0) & (dq != 0)
    return ((dy > 0) == (dq > 0))[ok].sum(), ok.sum()
def boot(d, wk):
    W_ = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = 0.10 / K
    return np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2])
win = {}
for lab, (a, b) in {"primary 2018-2021": (2018, 2021), "replication 2022-2026": (2022, 2026), "all 2018-2026": (2018, 2026)}.items():
    X = T[T.season.between(a, b)]; wk = (X.season * 100 + X.week).values; e0 = np.abs(X.ppr - X[nb]).values
    say(f"\n## {lab}: {len(X)} TE player-weeks, {X.season.nunique()} seasons; base MAE {e0.mean():.3f}, bias {(X[nb] - X.ppr).mean():+.3f}")
    for nm in list(VARS):
        sw_ = [ss(G, nm) for _, G in X.groupby(["season", "week"])]; ssr = sum(v[0] for v in sw_) / max(sum(v[1] for v in sw_), 1)
        e = np.abs(X.ppr - X[nm]).values; bias = (X[nm] - X.ppr).mean()
        if nm == nb: say(f"  {nm:40} MAE {e.mean():.3f} start/sit {ssr:.1%} bias {bias:+.3f}"); ss0, b0 = ssr, bias; continue
        d = e - e0; lo, hi = boot(d, wk); by = pd.Series(d).groupby(X.season.values).mean(); won = int((by < 0).sum())
        say(f"  {nm:40} MAE {e.mean():.3f} Δ{d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{len(by)} (" + " ".join(f"{s}:{v:+.3f}" for s, v in by.items()) + f") start/sit {ssr:.1%} ({100 * (ssr - ss0):+.1f}) bias {bias:+.3f}")
        win.setdefault(nm, {})[lab] = dict(hi=hi, won=won, n=len(by), dss=ssr - ss0, db=bias - b0)
# blend at the live TE weight (Sleeper rows, 2022-2025: the seasons the Sleeper file holds)
Bx = T[T.sl.notna()]; wkb = (Bx.season * 100 + Bx.week).values; pg0 = np.abs(Bx.ppr - (Bx.sl + 0.45 * (Bx[nb] - Bx.sl))).values
say(f"\n## page blend at TE weight 0.45 ({len(Bx)} rows with Sleeper, {Bx.season.min()}-{Bx.season.max()}; 2026 Sleeper isn't in this file): base page MAE {pg0.mean():.3f}")
for nm in list(VARS)[1:]:
    d = np.abs(Bx.ppr - (Bx.sl + 0.45 * (Bx[nm] - Bx.sl))).values - pg0; lo, hi = boot(d, wkb); by = pd.Series(d).groupby(Bx.season.values).mean()
    say(f"  {nm:40} page Δ{d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] better {int((by < 0).sum())}/{len(by)}"); win[nm]["blend"] = hi
say("\n## pass rule (PLAN.md)")
for nm, r in win.items():
    p, rp, al = r["primary 2018-2021"], r["replication 2022-2026"], r["all 2018-2026"]
    checks = {"1 primary MAE": p["hi"] < 0 and p["won"] >= 3, "2 start/sit": al["dss"] >= -SS_TOL, "3 bias": abs(al["db"]) <= BIAS_TOL,
              "4 replication": rp["won"] >= 3, "5 blend": r["blend"] < 0}
    say(f"  {nm:40} " + " ".join(f"{k} {'ok' if v else 'MISS'}" for k, v in checks.items()) + f" -> {'PASS' if all(checks.values()) else 'no'}")
T.to_csv(os.path.join(MY, "te_own_rows.csv.gz"), index=False, columns=["player_id", "season", "week", "ppr", "sl"] + list(VARS))
open(os.path.join(MY, "te_own_out.txt"), "w").write("\n".join(lines) + "\n")
