#!/usr/bin/env python3
"""Test 6 (PLAN.md, filed before the run): the class-year factor on a signed z-score. Built on run_t5.py.
usage: run_t6.py FRAME_DIR SEASONS_PKL TEAM_EPA_DIR OUT"""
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
W["pct"] = W.groupby("season").epa_t.rank(pct=True); W["pf"] = W.pct * W.f
W["raw_f"] = W.epa_t * W.f; W["zrf"] = W.groupby("season").raw_f.transform(lambda v: (v - v.mean()) / v.std(ddof=0))
W["paf"] = W.groupby("season").adj.rank(pct=True) * W.f
peak = W.sort_values("ys").groupby(["name", "yr"]).tail(1).set_index(["name", "yr"])
VARS = {"a) z x factor (reference)": ["zf"], "g) percentile x factor": ["pf"], "h) raw x factor, then z": ["zrf"], "i) z + factor as its own input": ["z", "f"]}
for c in ["zf", "pf", "zrf", "z", "f", "zaf", "paf", "za"]: X0[c] = [peak[c].get(k, np.nan) for k in key]
B = ["lr", "ed", "eb"]; P0 = score(X0[B]); PV = {nm: score(X0[B + c]) for nm, c in VARS.items()}
def rng_(d, kb):
    by = pd.Series(d).groupby(yrs).mean(); cl = by.index.values; G = {c: d[yrs == c] for c in cl}
    bs = [np.concatenate([G[c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(NB)]
    al = 0.10 / kb; lo, hi = np.quantile(bs, [al / 2, 1 - al / 2]); return d.mean(), lo, hi, int((by < 0).sum()), len(cl)
say(f"\nWR classes {yrs.min()}-{yrs.max()} ({len(F)}): base RPS {rps(P0, Y).mean():.4f}; peak yard-share season for every variant")
pa = rps(PV["a) z x factor (reference)"], Y); qual = {}
for nm, P in PV.items():
    m, lo, hi, won, n = rng_(rps(P, Y) - rps(P0, Y), 4)
    rl = max(ll(P[:, j], Y[:, j]).mean() - ll(P0[:, j], Y[:, j]).mean() for j in range(len(R))); okb = hi < 0 and won > n / 2 and rl <= 0.005
    line = f"  {nm:32} vs base {m:+.4f} [{lo:+.4f}, {hi:+.4f}] {won}/{n} {'PASS' if okb else 'no'}"
    if not nm.startswith("a)"):
        m2, lo2, hi2, w2, _ = rng_(rps(P, Y) - pa, 3); line += f" | vs a {m2:+.4f} [{lo2:+.4f}, {hi2:+.4f}]"
        if okb and hi2 >= 0 and lo2 <= 0 or (okb and hi2 < 0): qual[nm] = m
    say(line)
ch = min(qual, key=qual.get) if qual else None
say(f"rule: qualifying fixes {list(qual) or 'none'}; chosen {ch or 'none (a stays)'}")
QA = {"g) percentile x factor": ["paf"], "h) raw x factor, then z": None, "i) z + factor as its own input": ["za", "f"]}
if ch and QA.get(ch):
    Pq = score(X0[B + QA[ch]]); m, lo, hi, won, n = rng_(rps(Pq, Y) - rps(P0, Y), 4)
    say(f"  report only, {ch} on the QB-adjusted peak: vs base {m:+.4f} [{lo:+.4f}, {hi:+.4f}] {won}/{n}")
FA = pd.read_pickle(f"{FD}/frame_WR.pkl"); N = FA[FA.yr.between(2024, 2026)].reset_index(drop=True); XN = inputs(N, "WR"); kN = list(zip(N.name, N.yr))
for c in ["zf", "pf", "zrf", "z", "f", "paf", "za"]: XN[c] = [peak[c].get(k, np.nan) for k in kN]
k14 = R.index(14); Xa, Xb = prep(X0[B], XN[B]); N["today"] = fit_separate(Xa, Y, Xb)[:, k14]; cols = ["today"]
for nm, c in list(VARS.items()) + ([("QA " + ch[:2], QA[ch])] if ch and QA.get(ch) else []):
    Xa, Xb = prep(X0[B + c], XN[B + c]); N[nm[:5]] = fit_separate(Xa, Y, Xb)[:, k14]; cols.append(nm[:5])
say("\n2024-2026 class mean 14+ odds: " + "; ".join(f"{c}: " + " ".join(f"{k.strip()} {100 * G[k].mean():.0f}%" for k in cols) for c, G in N.groupby("yr")))
say("14+ odds (" + " | ".join(k.strip() for k in cols) + "):")
for nm in ["KC Concepcion", "Carnell Tate", "Jordyn Tyson", "Travis Hunter", "Tetairoa McMillan", "Marvin Harrison Jr.", "Malik Nabers", "Emeka Egbuka", "Jalen Royals"]:
    r = N[N.name == nm]
    if len(r): r = r.iloc[0]; say(f"  {nm:22} {int(r.yr)}  " + " ".join(f"{100 * r[c]:4.0f}%" for c in cols))
open(MYOUT, "w").write("\n".join(lines) + "\n")
