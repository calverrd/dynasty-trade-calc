#!/usr/bin/env python3
"""The step-by-step number against our own model and Sleeper's, each by itself, and what it adds to the live mix (PLAN.md). Scores 2018-2021 only; 2022-2025 are only fitted on, 2026 isn't read.
usage: (third_source/lab.py's folders) python3 read.py STEPS.pkl"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = sys.argv[1]; sys.argv = ["lab.py", "--none"]; sys.path[:0] = [os.path.join(HERE, "..")]
import numpy as np, pandas as pd            # noqa: E402,E401
from stamp import stamp                     # noqa: E402
s_ = importlib.util.spec_from_file_location("j153", os.path.join(HERE, "..", "espn_lines", "lab.py")); E = importlib.util.module_from_spec(s_); s_.loader.exec_module(E)      # J153's rows and the live form's fit; by path, since a helper is called lab too
C, J = E.C, E.J; K = ["season", "week", "player_id"]; VOL = [("p_tgt", "s_rec_tgt"), ("p_car", "s_rush_att"), ("p_att", "s_pass_att")]; POOL = {"QB": 18, "RB": 36, "WR": 48, "TE": 18}


def pairs(d, cols):
    """two startable men at a position in a week (top 18, 36, 48, 18 by any of the numbers): how often each number has the better one higher"""
    w, n = 0, 0
    for (_, _, p), g in d.groupby(["season", "week", "position"]):
        r = np.column_stack([g[c].rank(ascending=False, method="first") for c in cols]); a = g[(r <= POOL[p]).any(axis=1)][cols + ["ppr"]].to_numpy(float); i, j = np.triu_indices(len(a), 1); D = a[i] - a[j]; ok = (D != 0).all(axis=1); w = w + (np.sign(D[ok][:, :-1]) == np.sign(D[ok][:, -1:])).sum(0); n += ok.sum()
    return {c: round(100 * x / n, 1) for c, x in zip(cols, w)}, int(n)


print(stamp(__file__)); G, F = E.rows(); P = pd.read_pickle(FILE); P["player_id"] = P.player_id.astype(object); n = len(G); G = G.merge(P[K + ["steps", "rtd", "ctd", "ptd"] + [a for a, _ in VOL]], on=K, how="left"); assert len(G) == n and G.steps.notna().all()
G["stgap"] = G.steps - G.sl; S, V = ["steps", "stgap"], []
for a, b in VOL: G["g" + a[1:]] = (G[a] - G[b]).fillna(0); V.append("g" + a[1:])
G["g_td"] = (G.rtd + G.ctd - G.s_rec_td - G.s_rush_td).fillna(0); G["g_ptd"] = (G.ptd - G.s_pass_td).fillna(0).where(G.position == "QB", 0); V += ["g_td", "g_ptd"]
tr, te = G[G.season.isin(E.NEW)].copy(), G[G.season.isin(E.OLD)].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0
for x in (tr, te): x["ep"] = C.curve(tc, x); x["E"] = (x.inc + C.WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS
for c, f in (("now", FE), ("now+", FE + S), ("now++", FE + S + V), ("espn", FE + J.NEW), ("espn+", FE + J.NEW + S), ("espn++", FE + J.NEW + S + V)): te[c] = (te.E + np.where(h, C.Fit(tr, f, base="E")(te), 0)).clip(lower=0).values
err = lambda q, c: ((q[c] - q.ppr) ** 2).mean(); miss = lambda q, c: (q[c] - q.ppr).abs().mean(); own = te[te.has_ours > 0].reset_index(drop=True)
print(f"\nBy itself, 2018-2021, the {len(own)} games our own model has a number for. Average miss in points, then the better of two startable men higher")
for p in C.POS + ["all"]: q = own if p == "all" else own[own.position == p]; r, k = pairs(q, ["ours", "steps", "sl"]); print(f"  {p:3} ({len(q)}): our model {miss(q, 'ours'):.2f}, step by step {miss(q, 'steps'):.2f}, Sleeper {miss(q, 'sl'):.2f} | {r['ours']}, {r['steps']}, {r['sl']} of 100 ({k} pairs)")
print(f"\nIn the live mix, all {len(te)} games of 2018-2021, squared error (fits on 2022-2025). +: its points and the gap to Sleeper's. ++: its targets, carries, throws and touchdowns too")
for p in C.POS + ["all"]: q = te if p == "all" else te[te.position == p]; print(f"  {p:3}: now {err(q, 'now'):.2f}, + {err(q, 'now+') - err(q, 'now'):+.3f}, ++ {err(q, 'now++') - err(q, 'now'):+.3f} | with ESPN in {err(q, 'espn'):.2f}, + {err(q, 'espn+') - err(q, 'espn'):+.3f}, ++ {err(q, 'espn++') - err(q, 'espn'):+.3f}")
for c, b in (("now+", "now"), ("espn+", "espn")): d, lo, hi, up, m = J.gap(te.reset_index(drop=True), c, b); print(f"  {c} against {b}: {d:+.3f} [95% {lo:+.3f}, {hi:+.3f}], lower in {up} of {m} seasons; pairs {pairs(te, [c, b])[0]}")
print("\nThe same pairs for all five, games our own model has a number for: " + "; ".join(f"{p} {', '.join(f'{c} {v}' for c, v in pairs(own if p == 'all' else own[own.position == p], ['ours', 'steps', 'sl', 'now', 'now+'])[0].items())}" for p in C.POS + ["all"]))
