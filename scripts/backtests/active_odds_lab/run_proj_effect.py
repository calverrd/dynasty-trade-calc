#!/usr/bin/env python3
"""Active-odds lab, Stage B (PLAN.md, as amended after Fable's review): what projection x P(active) does for
Questionable players. Run from the frame folder build_frame_ph.py wrote (train.pkl, games.pkl, F.pkl, out.pkl,
ph_pass*.pkl).
- Projections: the lab recipe (pl_base.py, exec'd unchanged) walk-forward. Played weeks: its own base run. Sat weeks:
  the placeholder rows (built as upcoming rows from the games before), predicted by the same per-season fit.
- Expected number = projection x P(active), graded on squared error and bias (MAE would reward shading down).
- "If he plays" = the projection, graded on MAE over played weeks only (report).
- Start/sit in points: in each position-week, each Questionable player against every other player in the position's
  start/sit tier (by today's projection); each method starts the one it ranks higher; score = the actual points of
  the started player, summed. Compared per decision.
usage: run_proj_effect.py PL_BASE P_ACTIVE_CSV VARIANT LAST OUT_DIR [--smoke]
  VARIANT = Stage A's winning column in p_active.csv.gz; --smoke: 2024 only, P(active) shuffled (a code check)"""
import os, sys, glob, numpy as np, pandas as pd
PLB, PAC, VARN, LAST, OUTD = sys.argv[1:6]; LAST = int(LAST); SMOKE = "--smoke" in sys.argv; os.makedirs(OUTD, exist_ok=True)
FIRST = 2020                                                                    # PLAN: Stage A's scored seasons
os.environ["PL_SEASONS"] = ",".join(str(s) for s in ([2024] if SMOKE else range(FIRST, LAST + 1)))
SRC = open(PLB).read(); MARK = "\nrun('base'); score('base')"
assert MARK in SRC, "pl_base.py's run marker moved"   # (Fable) fail, don't rerun silently
sys.argv = ["x"]; exec(compile(SRC.split(MARK)[0], "pl_base.py", "exec"))
TIER = {"QB": (6, 16), "RB": (12, 36), "WR": (12, 36), "TE": (6, 16)}           # PLAN start/sit tiers (the scorecard's)
K, NB, LEVEL = 1, 3000, 0.90
SS_TOL = 0.25                                                                   # PLAN amendment: points per decision (hand-set, no source)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
rng = np.random.default_rng(20)
# ---- projections: played weeks (base run) and sat weeks (placeholders), same per-season fits
PH = pd.concat([pd.read_pickle(f) for f in sorted(glob.glob("ph_pass*.pkl"))], ignore_index=True)
PH = PH[PH.season.isin(SEASONS) & PH.implied_team_total.notna()].reset_index(drop=True)
for c in ["isQB", "isRB", "isWR"]:
    if c not in PH: PH[c] = (PH.position == c[2:]).astype(float)
pr, ph = run("base"); D["proj"] = (0.5 * pr + 0.5 * ph).clip(lower=0)
PH["proj"] = np.nan
for S in SEASONS:
    tr_all = D[D.season < S]
    for p in POS:
        te = PH[(PH.season == S) & (PH.position == p)]
        if not len(te): continue
        if p == "TE": tr, feats = tr_all, F + ISP
        else: tr, feats = tr_all[tr_all.position == p], F
        a, b = fit(tr, te, feats); PH.loc[te.index, "proj"] = np.clip(0.5 * a + 0.5 * b, 0, None)
A = pd.read_csv(PAC); A = A[(A.st == "Questionable") & A.season.isin(SEASONS)].rename(columns={"gsis_id": "player_id"})
assert VARN in A.columns, f"no column {VARN!r} in {PAC}"
if SMOKE: A[VARN] = rng.permutation(A[VARN].values); say("SMOKE RUN: P(active) shuffled; no number below is a result")
# a Questionable week with a real frame row is scored on it, whatever the label (about 40 no-snap weeks have one); the rest
# of the no-snap weeks use their placeholder row (the build left out placeholders for weeks it has)
fr = A.merge(D[["player_id", "season", "week", "position", "proj", "ppr"]], on=["player_id", "season", "week", "position"])
played = fr[fr.y == 1]
done = set(zip(fr.player_id, fr.season, fr.week))
PH = PH[[k not in done for k in zip(PH.player_id, PH.season, PH.week)]]
last = (D.season * 100 + D.week).max(); PH = PH[(PH.season * 100 + PH.week) <= last]   # the build's upcoming week: not scored
sat = pd.concat([fr[fr.y == 0], A[A.y == 0].merge(PH[["player_id", "season", "week", "proj"]], on=["player_id", "season", "week"]).assign(ppr=0.0)], ignore_index=True)
say(f"Questionable player-weeks {len(A)} ({A.season.min()}-{A.season.max()}): played with a frame row {len(played)} of {int((A.y == 1).sum())}, "
    f"sat with a placeholder projection {len(sat)} of {int((A.y == 0).sum())}")
X = pd.concat([played, sat], ignore_index=True); X["new"] = X.proj * X[VARN]; y = X.ppr.values
def boot(d, wk):
    W = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W["sum"].values, W["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = (1 - LEVEL) / K
    return np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2])
d = (y - X.new.values) ** 2 - (y - X.proj.values) ** 2; lo, hi = boot(d, (X.season * 100 + X.week).values)
by = pd.Series(d).groupby(X.season.values).mean(); won = int((by < 0).sum())
say(f"\n## expected number: squared error today {((y - X.proj) ** 2).mean():.2f} -> x P(active) {((y - X.new) ** 2).mean():.2f}: Δ{d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] better {won}/{len(by)} ("
    + " ".join(f"{s}:{v:+.2f}" for s, v in by.items()) + ")")
say(f"   bias today {(X.proj - y).mean():+.2f} -> {(X.new - y).mean():+.2f}")
say(f"## if he plays (report): MAE over played weeks {np.abs(played.ppr - played.proj).mean():.2f}; actual - projection by practice status: "
    + ", ".join(f"{k} {(g.ppr - g.proj).mean():+.2f} (n {len(g)})" for k, g in played.groupby("pr")))
# ---- start/sit in points
others = D[D.season.isin(SEASONS)][["player_id", "season", "week", "position", "proj", "ppr"]]
pts = {"base": 0.0, "new": 0.0}; nd = 0; per_season = {}
for (s, w, pos), G in X.groupby(["season", "week", "position"]):
    O = others[(others.season == s) & (others.week == w) & (others.position == pos) & ~others.player_id.isin(G.player_id)]
    allr = pd.concat([O.assign(isq=False, newp=O.proj), G[["player_id", "proj", "ppr", "new"]].rename(columns={"new": "newp"}).assign(isq=True)])
    allr["rk"] = allr.proj.rank(ascending=False, method="first"); lo_, hi_ = TIER[pos]; allr = allr[allr.rk.between(lo_, hi_)]
    q, o = allr[allr.isq], allr[~allr.isq]
    for _, a in q.iterrows():
        for _, b in o.iterrows():
            nd += 1; pb = a.ppr if a.proj >= b.proj else b.ppr; pn = a.ppr if a.newp >= b.newp else b.ppr
            pts["base"] += pb; pts["new"] += pn; per_season[s] = per_season.get(s, 0.0) + (pn - pb)
dss = (pts["new"] - pts["base"]) / max(nd, 1)
say(f"## start/sit in points: {nd} decisions; points started per decision today {pts['base'] / max(nd, 1):.3f} -> {pts['new'] / max(nd, 1):.3f} ({dss:+.3f}); by season "
    + " ".join(f"{s}:{v:+.1f}" for s, v in sorted(per_season.items())))
need = 5 if not SMOKE else 1
ok = hi < 0 and won >= min(need, len(by)) and dss >= -SS_TOL
say(f"\n## pass rule (PLAN.md amendments): squared error range below 0, better in 5+ of 7 seasons, start/sit not worse by more than {SS_TOL} points per decision -> {'PASS' if ok else 'no'}")
open(os.path.join(OUTD, "proj_effect_out.txt" if not SMOKE else "proj_effect_smoke.txt"), "w").write("\n".join(lines) + "\n")
