#!/usr/bin/env python3
"""Active-odds lab, Stage B (PLAN.md): what projection x P(active) does to Questionable players' weekly projections.
Projections: the lab recipe's walk-forward base run (pl_base.py, exec'd unchanged). Run from the frame folder.
usage: run_proj_effect.py PL_BASE P_ACTIVE_CSV VARIANT SLEEPER_PKL LAST OUT_DIR [--smoke]
  VARIANT = Stage A's winning column name in p_active.csv.gz; --smoke: one season, P(active) shuffled (a code check)"""
import os, sys, numpy as np, pandas as pd
PLB, PAC, VARN, SLP, LAST, OUTD = sys.argv[1:7]; LAST = int(LAST); SMOKE = "--smoke" in sys.argv; os.makedirs(OUTD, exist_ok=True)
FIRST = 2020                                                                    # PLAN: Stage A's scored seasons
os.environ["PL_SEASONS"] = ",".join(str(s) for s in ([2024] if SMOKE else range(FIRST, LAST + 1)))
sys.argv = ["x"]; exec(compile(open(PLB).read().split("\nrun('base'); score('base')")[0], "pl_base.py", "exec"))
TIER = {"QB": (6, 16), "RB": (12, 36), "WR": (12, 36), "TE": (6, 16)}           # PLAN start/sit tiers (scorecard's)
BLEND = {"QB": 0.6, "RB": 0.25, "WR": 0.30, "TE": 0.45}                         # live page weights (N-rows in NUMBERS.md)
K, NB, LEVEL, SS_TOL = 1, 3000, 0.90, 0.005
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
rng = np.random.default_rng(20)
pr, ph = run("base"); D["proj"] = (0.5 * pr + 0.5 * ph).clip(lower=0)
F_ = D[D.season.isin(SEASONS) & D.proj.notna()][["player_id", "season", "week", "position", "proj", "ppr"]].copy()
A = pd.read_csv(PAC); A = A[(A.st == "Questionable") & A.season.isin(SEASONS)].rename(columns={"gsis_id": "player_id"})
assert VARN in A.columns, f"no column {VARN!r} in {PAC}"
if SMOKE: A[VARN] = rng.permutation(A[VARN].values); say("SMOKE RUN: P(active) shuffled; no number below is a result")
# Questionable rows: played (a frame row that week) or sat (y = 0: stand-in projection carried from his last frame row)
Q = A.merge(F_, on=["player_id", "season", "week", "position"], how="left")
F_["t"] = F_.season * 100 + F_.week; Q["t"] = Q.season * 100 + Q.week
last = pd.merge_asof(Q.sort_values("t"), F_.sort_values("t")[["player_id", "season", "t", "proj"]].rename(columns={"proj": "p_last", "season": "s_last"}), on="t", by="player_id", allow_exact_matches=False)
nxt = pd.merge_asof(Q.sort_values("t"), F_.sort_values("t")[["player_id", "season", "t", "proj"]].rename(columns={"proj": "p_next", "season": "s_next"}), on="t", by="player_id", allow_exact_matches=False, direction="forward")
Q = Q.sort_values("t").reset_index(drop=True); Q["p_last"] = last.p_last.where(last.s_last == Q.season).values; Q["p_next"] = nxt.p_next.where(nxt.s_next == Q.season).values
played, sat = Q.proj.notna(), Q.proj.isna() & (Q.y == 0)
drop_act = Q.proj.isna() & (Q.y == 1)          # active, but the frame has no row (it keeps fantasy-relevant games only)
Q["act"] = np.where(played, Q.ppr, 0.0)
say(f"Questionable player-weeks {len(Q)} ({Q.season.min()}-{Q.season.max()}): played with a projection {played.sum()}, sat {sat.sum()} "
    f"(stand-in found {Q[sat].p_last.notna().sum()}), active with no frame row (dropped) {drop_act.sum()}")
def rows(alt):
    X = Q[played | sat].copy(); X["base"] = np.where(X.proj.notna(), X.proj, X[alt]); X = X[X.base.notna()]
    X["new"] = X.base * X[VARN]; return X
def boot(d, wk):
    W = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W["sum"].values, W["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = (1 - LEVEL) / K
    return np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2])
def startsit(X):
    """pairs in the same position-week, one Questionable player and anyone else, both inside the start/sit tier by the base
    projection; share ordered right by base vs by new"""
    out = {"base": [0, 0], "new": [0, 0]}
    for (s, w, pos), G in F_[F_.season.isin(X.season.unique())].groupby(["season", "week", "position"]):
        q = X[(X.season == s) & (X.week == w) & (X.position == pos)]
        if not len(q): continue
        oth = G[~G.player_id.isin(q.player_id)][["proj", "ppr"]].rename(columns={"ppr": "act"}).assign(newp=lambda d: d.proj, isq=False)
        allr = pd.concat([oth, q[["base", "act", "new"]].rename(columns={"base": "proj", "new": "newp"}).assign(isq=True)])
        allr["rk"] = allr.proj.rank(ascending=False, method="first"); lo, hi = TIER[pos]; allr = allr[allr.rk.between(lo, hi)]
        qq, oo = allr[allr.isq], allr[~allr.isq]
        for _, a in qq.iterrows():
            for _, b in oo.iterrows():
                if a.act == b.act: continue
                win = a.act > b.act
                for k, col in (("base", "proj"), ("new", "newp")):
                    if a[col] != b[col]: out[k][0] += int((a[col] > b[col]) == win); out[k][1] += 1
    return {k: v[0] / max(v[1], 1) for k, v in out.items()}, out["base"][1]
for alt, lab in (("p_last", "sat weeks: his last projection that season"), ("p_next", "check: sat weeks use his next projection")):
    X = rows(alt); y = X.act.values; e0, e1 = np.abs(y - X.base.values), np.abs(y - X.new.values); d = e1 - e0
    lo, hi = boot(d, (X.season * 100 + X.week).values); by = pd.Series(d).groupby(X.season.values).mean(); won = int((by < 0).sum())
    say(f"\n## {lab}: {len(X)} rows ({(X.y == 0).sum()} sat)")
    say(f"  MAE today {e0.mean():.3f} -> x P(active) {e1.mean():.3f}: Δ{d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] better {won}/{len(by)} (" + " ".join(f"{s}:{v:+.3f}" for s, v in by.items()) + ")")
    say(f"  bias today {(X.base - X.act).mean():+.3f} -> {(X.new - X.act).mean():+.3f}")
    if alt == "p_last":
        ss, npair = startsit(X); main = dict(hi=hi, won=won, n=len(by), dss=ss["new"] - ss["base"])
        say(f"  start/sit, Questionable vs others in the tier ({npair} pairs): today {ss['base']:.1%} -> {ss['new']:.1%} ({100 * (ss['new'] - ss['base']):+.1f})")
# page level (reported, not gating): Sleeper's rows exist for 2022-2025 frame rows only, carried forward the same way
SL = pd.read_pickle(SLP).rename(columns={"sl": "slp"}); X = rows("p_last").merge(SL[["player_id", "season", "week", "slp"]], on=["player_id", "season", "week"], how="left")
if len(X) and X.slp.notna().any():
    SLf = SL.assign(t=SL.season * 100 + SL.week).sort_values("t")
    X = X.sort_values("t").reset_index(drop=True); fw = pd.merge_asof(X[["t", "player_id"]], SLf[["player_id", "season", "t", "slp"]].rename(columns={"slp": "sl_last", "season": "s2"}), on="t", by="player_id", allow_exact_matches=False)
    X["slp"] = X.slp.fillna(pd.Series(fw.sl_last.where(fw.s2.values == X.season.values).values, index=X.index)); X = X[X.slp.notna()]
    w = X.position.map(BLEND); pg0 = X.slp + w * (X.base - X.slp); pg1 = (X.slp + w * (X.base - X.slp)) * X[VARN]
    say(f"\n## page level (Sleeper blend, {X.season.min()}-{X.season.max()}, {len(X)} rows; not gating): MAE {np.abs(X.act - pg0).mean():.3f} -> {np.abs(X.act - pg1).mean():.3f}")
say("\n## pass rule (PLAN.md): MAE range below 0, better in 5+ of 7 seasons, start/sit not worse by more than 0.5 point")
need = 5 if not SMOKE else 1
say(f"  -> {'PASS' if main['hi'] < 0 and main['won'] >= min(need, main['n']) and main['dss'] >= -SS_TOL else 'no'}")
open(os.path.join(OUTD, "proj_effect_out.txt" if not SMOKE else "proj_effect_smoke.txt"), "w").write("\n".join(lines) + "\n")
