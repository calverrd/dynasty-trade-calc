"""Prospects 2.0 sorted by its Proj best 2 column, against today's sort and the other option (PLAN.md, filed with this file before its run).
usage: BASE=<checkout> RAW_DIR=<any folder> DRAFTS=<draft_picks.csv> python3 check.py {check|run}"""
import importlib.util, os, sys; MODE = sys.argv[1] if len(sys.argv) > 1 else ""; HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["lab.py"]; F = os.path.join(HERE, "..", "wr_fix"); sys.path.insert(0, F); _s = importlib.util.spec_from_file_location("wrfix", os.path.join(F, "lab.py")); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
import numpy as np, pandas as pd; PR, LV = M.PR, M.LV; POS = ("WR", "RB", "TE", "QB"); L = []; say = lambda s="": (print(s, flush=True), L.append(str(s)))
f3 = lambda g: f"{100 * g[0]:+.2f} [95% {100 * g[1]:+.2f}, {100 * g[2]:+.2f}], better in {g[3]} of 13, same in {g[4]}"


def three(g, p): S = LV.SPEC[p]; return (g.p_second * S["second"] + g.p_head * (S["head"] - S["second"]) + g.p_top * (S["top"] - S["head"])).values


def upside(g, k):   # pairs inside a class where the list, sorted by k, shows a lower tier above a higher one
    c = [t["min"] for t in LV.SPEC[g.pos.iloc[0]]["tiers"]] if "tiers" in LV.SPEC[g.pos.iloc[0]] else CUTS[g.pos.iloc[0]]; n = b = 0
    for _, q in g.groupby("yr"):
        t = np.array([sum(v >= x for x in c) for v in q.p_head]); s = q[k].values; i, j = np.triu_indices(len(q), 1); d = (s[i] - s[j]) * (t[i] - t[j]); n += int((t[i] != t[j]).sum()); b += int((d < 0).sum())
    return b, n


import json; CUTS = {p: [t["min"] for t in v["tiers"]] for p, v in json.load(open(os.path.join(M.BASE, "data", "prospects-beta.json")))["pos"].items()}
T = PR.frame().sort_values(["pos", "yr", "pick"], kind="stable").reset_index(drop=True); G = {p: T[T.pos == p].reset_index(drop=True) for p in POS}
P = lambda s, g: PR.pairs(np.asarray(s, float), g.best_two.values, g.yr.values)

if MODE == "check":
    for p, g in G.items():
        assert g.projected.notna().all() and g.yr.nunique() == 13 and g.yr.min() == 2011 and g.yr.max() == 2023; assert PR.share(P(g.best_two, g)) == 1 and PR.share(P(-g.best_two, g)) == 0
        moved = np.mean([(q.projected.rank().values != q.p_head.rank().values).mean() for _, q in g.groupby("yr")]); assert moved > 0, p; print(f"{p}: {len(g)} drafted, {moved:.0%} of rows sit elsewhere when sorted by Proj best 2; ties in it {(g.duplicated(['yr', 'projected'])).sum()}")
    w = json.load(open(os.path.join(M.BASE, "data", "prospects-beta.json")))["pos"]; bad = 0   # the page's file holds the same projections
    for p, g in G.items(): f = w[p]["fields"]; m = {(r[f.index("yr")], r[f.index("pk")]): r[f.index("pb")] for r in w[p]["rows"]}; bad += sum(abs(m[(y, k)] - v) > .051 for y, k, v in zip(g.yr, g.pick, g.projected))
    assert not bad, bad; print("the page's Proj best 2 is this column for every one of them")
elif MODE == "run":
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"
    A = M.frame(); six = M.pts(M.held("tab", A)); assert (A.pick.values == G["WR"].pick.values).all(); stop = []
    say("Drafted players, classes 2011-2023, each held out; pairs in the right order, in 100, by points apart: " + ", ".join(f"{p} {len(g)}" for p, g in G.items()))
    for p, g in G.items():
        a, b, o = P(g.projected, g), P(g.p_head, g), P(six if p == "WR" else three(g, p), g); d = PR.gap(a, b, .025); x, n = upside(g, "projected")
        say(f"\n{p}: Proj best 2 {PR.share(a):.1%}, today's odds {PR.share(b):.1%}, the other option {PR.share(o):.1%}, draft pick {PR.share(P(g.cap, g)):.1%}\n  against today's sort: {f3(d)}\n  against the other option: {f3(PR.gap(a, o, .025))}\n  a lower tier above a higher one: {x} of {n} pairs from different tiers ({x / n:.1%})")
        if d[2] < 0: stop.append(p)
    al = [{(p, c): v for p, g in G.items() for c, v in P(g[k], g).items()} for k in ("projected", "p_head")]; A4, B4 = ({c: tuple(np.sum([q[(p, c)] for p in POS], 0)) for c in range(2011, 2024)} for q in al); d = PR.gap(A4, B4, .025)
    say(f"\nAll four together against today's sort: {f3(d)}"); stop += ["all four together"] * (d[0] < 0); say("\nThe rule: " + (f"STOP, back to the owner: {', '.join(stop)}" if stop else "no reason to stop"))
    open(out, "w").write("\n".join(L) + "\n")
else: sys.exit(__doc__)
