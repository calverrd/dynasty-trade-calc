#!/usr/bin/env python3
"""Test 5 (PLAN.md, filed before the run): which college season WR EPA per target is read from, and a QB / offense
adjustment. usage: run_t5.py FRAME_DIR SEASONS_PKL TEAM_EPA_DIR OUT"""
import sys, os, glob, numpy as np, pandas as pd
T4 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_t4.py"); FD, SP, TD, OUT = sys.argv[1:5]; MYOUT = OUT
__file__ = os.path.abspath(T4); sys.argv = ["x", FD, SP, "/dev/null"]
exec(compile(open(T4).read().split("\nP0 = score(")[0], "run_t4.py", "exec")); lines.clear()
# teammates' EPA per target (other targets on his team that season, 100+ of them)
TM = pd.concat([pd.read_csv(f) for f in glob.glob(f"{TD}/team_*.csv")]).drop_duplicates(["season", "player_name", "targets"])
TM = TM.set_index(["player_name", "season", "targets"]).oth_epa
W = S[ok].copy()
W["oth"] = [TM.get((n, s, t), np.nan) for n, s, t in zip(W.name, W.season, W.tg.astype(int))]
say(f"WR seasons with 30+ targets: {len(W)}; teammates' EPA matched for {W.oth.notna().mean():.0%} (by class: " +
    " ".join(f"{int(c)}:{v:.0%}" for c, v in W.groupby('yr').oth.apply(lambda x: x.notna().mean()).items()) + ")")
W["adj"] = W.epa_t - W.oth
zs = lambda c: W.groupby("season")[c].transform(lambda v: (v - v.mean()) / v.std(ddof=0))
W["z"], W["za"] = zs("epa_t"), zs("adj")
W["zf"], W["zaf"] = W.z * W.f, W.za * W.f
g = W.sort_values(["season"]).groupby(["name", "yr"])
peak = W.sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])
last = W.sort_values("season").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])
def wmean(G, c): G = G.dropna(subset=[c]); return np.average(G[c], weights=G.tg) if len(G) else np.nan
last2 = W.sort_values("season").groupby(["name", "yr"]).tail(2).groupby(["name", "yr"]).apply(lambda G: wmean(G, "zf"), include_groups=False)
car = W.groupby(["name", "yr"]).apply(lambda G: wmean(G, "zf"), include_groups=False)
VARS = {"a) peak season (test 4 candidate)": peak.zf, "b) latest season": last.zf, "c) last two seasons": last2, "d) all seasons": car,
        "e) QB-adjusted, peak season": peak.zaf, "f) QB-adjusted, latest season": last.zaf}
for nm, v in VARS.items(): X0[nm] = [v.get(k, np.nan) for k in key]
B = ["lr", "ed", "eb"]; P0 = score(X0[B]); PV = {nm: score(X0[B + [nm]]) for nm in VARS}
def rng_(d, kb):
    by = pd.Series(d).groupby(yrs).mean(); cl = by.index.values; G = {c: d[yrs == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    al = 0.10 / kb; lo, hi = np.quantile(bs, [al / 2, 1 - al / 2]); return d.mean(), lo, hi, int((by < 0).sum()), len(cl)
say(f"\nWR classes {yrs.min()}-{yrs.max()} ({len(F)}): base (rank, early declare, early breakout) RPS {rps(P0, Y).mean():.4f}")
pa = rps(PV["a) peak season (test 4 candidate)"], Y); res = {}
for nm, P in PV.items():
    m, lo, hi, won, n = rng_(rps(P, Y) - rps(P0, Y), 6)
    rl = max(ll(P[:, j], Y[:, j]).mean() - ll(P0[:, j], Y[:, j]).mean() for j in range(len(R))); ok_b = hi < 0 and won > n / 2 and rl <= 0.005
    line = f"  {nm:36} vs base {m:+.4f} [{lo:+.4f}, {hi:+.4f}] {won}/{n} {'PASS' if ok_b else 'no'}"
    if not nm.startswith("a)"):
        m2, lo2, hi2, won2, _ = rng_(rps(P, Y) - pa, 5); line += f" | vs a {m2:+.4f} [{lo2:+.4f}, {hi2:+.4f}] {won2}/{n}"; res[nm] = ok_b and hi2 < 0
    say(line + f"  (found {X0[nm].notna().mean():.0%})")
win = [k for k, v in res.items() if v]
say(f"rule: replaces a only if it passes vs base and beats a -> {win or 'none; a stays the January candidate'}")
# ---- 2024-2026 classes
FA = pd.read_pickle(f"{FD}/frame_WR.pkl"); N = FA[FA.yr.between(2024, 2026)].reset_index(drop=True); XN = inputs(N, "WR"); kN = list(zip(N.name, N.yr))
k14 = R.index(14); Xa, Xb = prep(X0[B], XN[B]); N["today"] = fit_separate(Xa, Y, Xb)[:, k14]
for nm, v in VARS.items():
    XN[nm] = [v.get(k, np.nan) for k in kN]; Xa, Xb = prep(X0[B + [nm]], XN[B + [nm]]); N[nm[:2]] = fit_separate(Xa, Y, Xb)[:, k14]
cols = ["today"] + [nm[:2] for nm in VARS]
say("\n2024-2026 class mean 14+ odds: " + "; ".join(f"{c}: " + " ".join(f"{k}{100 * G[k].mean():.0f}%" for k in cols) for c, G in N.groupby("yr")))
say("14+ odds, 2024-2026 classes (today | a b c d e f):")
show = ["KC Concepcion", "Carnell Tate", "Jordyn Tyson", "Travis Hunter", "Tetairoa McMillan", "Marvin Harrison Jr.", "Malik Nabers", "Emeka Egbuka", "Makai Lemon", "Jalen Royals"]
for nm in show:
    r = N[N.name == nm]
    if len(r): r = r.iloc[0]; say(f"  {nm:22} {int(r.yr)}  {100 * r.today:3.0f}% | " + " ".join(f"{100 * r[c]:3.0f}%" for c in cols[1:]))
P = W[W.name.isin(["KC Concepcion"])][["season", "tg", "ys", "epa_t", "oth", "z", "za"]].round(2)
say("\nKC Concepcion's seasons (EPA per target, teammates' EPA per target, z, QB-adjusted z):\n" + P.to_string(index=False))
N.to_csv(os.path.join(os.path.dirname(MYOUT), "t5_2024_26.csv"), index=False, columns=["name", "yr", "class_rank"] + cols)
open(MYOUT, "w").write("\n".join(lines) + "\n")
