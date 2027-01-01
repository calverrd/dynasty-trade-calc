#!/usr/bin/env python3
"""J163 (PLAN.md): title odds on the eve of the playoffs against who won. usage: python3 lab.py ROWS.jsonl[,...] {--look|--made|--power|--trial|--test}      --made: champions drawn from the chances themselves (the check of this file); --look: part 1, the real ones, out/look.txt
part 2: --power: how often the form passes on made-up champions of leagues read already, 1,100 a set; --trial: the same on the new ones; --test: who really won there, once, out/run.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
EDGE = [-1, .05, .1, .15, .2, .25, .3, .4, .5, 1]; NAME = {"D": "the dynasty page", "E": "the redraft page", "C": "a coin for every game"}
KS = ["1", "0.8", "0.6", "0.4", "0.2", "0"]
PAIR = {"The dynasty page": ("N", "D"), "The redraft page": ("Y", "E")}; PAIR = {k: v for k, v in PAIR.items() if os.environ.get("PAGE", "dynasty") in k}      # Amendment 1: PAGE=dynasty on the dynasty leagues, PAGE=redraft on the redraft ones
LEAST, FAR, MANY, CLEAR = 800, 4, 200, 90      # N351
nm = lambda c: NAME.get(c) or ("points so far and the lineup" if c[0] == "X" else "the redraft page's lineups") + f", edge x {c[1:]}"


def gap(x, a, b, draws=4000, seed=163):
    d = ((x[a] - x.y) ** 2 - (x[b] - x.y) ** 2).groupby(x.lg).agg(["sum", "size"]).values; r = np.random.default_rng(seed); i = r.integers(0, len(d), (draws, len(d))); z = d[i].sum(1); z = z[:, 0] / z[:, 1]; return d[:, 0].sum() / d[:, 1].sum(), *np.percentile(z, [2.5, 97.5])


def ll(x, c): p = np.clip(x[c], 1e-4, 1 - 1e-4); return -(x.y * np.log(p) + (1 - x.y) * np.log(1 - p))


def tell(t, x):
    L = x.drop_duplicates("lg"); print(f"\n{t}: {len(L)} league seasons, {len(x)} teams in the playoffs, seasons " + " ".join(f"{s}:{n}" for s, n in L.groupby("s").size().items()) + "; places " + " ".join(f"{p}:{n}" for p, n in L.groupby("p").size().items()) + f"; reseeded {int(L.reseed.sum())}; lg by kind " + " ".join(f"{k}:{n}" for k, n in L.groupby("kind").size().items()))
    for c in ["C", "D", "E", *[f"X{k}" for k in KS], *[f"E{k}" for k in KS[1:]]]:
        g = gap(x, c, "C") if c != "C" else (0, 0, 0); print(f"  {nm(c):46s} Brier {((x[c] - x.y) ** 2).mean():.5f}, log loss {ll(x, c).mean():.5f}" + ("" if c == "C" else f" | less the coin {g[0]:+.5f} [95% {g[1]:+.5f}, {g[2]:+.5f}], better in {sum(((v[c] - v.y) ** 2).mean() < ((v.C - v.y) ** 2).mean() for _, v in x.groupby('s'))} of {x.s.nunique()} seasons"))
    for c in ("D", "E", "X1", "X0.6", "C"):
        b = x.assign(q=pd.cut(x[c], EDGE)).groupby("q", observed=True).agg(c=(c, "mean"), y=("y", "mean"), n=("y", "size")); print(f"  {nm(c)}, said / did (teams): " + "; ".join(f"{100 * r.c:.0f} / {100 * r.y:.0f} ({r.n})" for r in b.itertuples()))
    for a, b in (("E", "D"), ("X1", "D"), ("X1", "E")): g = gap(x, a, b); print(f"  {nm(a)} less {nm(b)}: {g[0]:+.5f} [95% {g[1]:+.5f}, {g[2]:+.5f}]; by season " + " ".join(f"{s} {((v[a] - v.y) ** 2 - (v[b] - v.y) ** 2).mean():+.5f}" for s, v in x.groupby("s")))
    for f in "XE":
        pick = lambda z: min(KS, key=lambda k: ll(z, f + k).mean()); print(f"  the later rounds' edge, {'points so far and the lineup' if f == 'X' else 'the lineups alone'}: best by log loss x {pick(x)}; leaving one season out " + ", ".join(f"{s} x {pick(x[x.s != s])}" for s in sorted(x.s.unique())))
    for k, v in x.groupby("bye"): print(f"  {'teams with a bye' if k else 'teams without one'} ({len(v)}): won {100 * v.y.mean():.1f}%; said " + ", ".join(f"{nm(c)} {100 * v[c].mean():.1f}" for c in ("C", "D", "E", "X1")))



def bands(x, c, draws=2000):
    """bands of the chance with MANY teams or more, and those surely FAR points off (the 99% range of the gap, redrawing leagues, leaves 0 out)"""
    r = np.random.default_rng(7); q = pd.cut(x[c], EDGE); out = []
    for b, v in x.groupby(q, observed=True):
        if len(v) < MANY: continue
        e = (v[c] - v.y).groupby(v.lg).agg(["sum", "size"]).values; i = r.integers(0, len(e), (draws, len(e))); z = e[i].sum(1); lo, hi = np.percentile(z[:, 0] / z[:, 1], [.5, 99.5]); g = (v[c] - v.y).mean(); out.append((v[c].mean(), v.y.mean(), len(v), abs(g) >= FAR / 100 and lo * hi > 0))
    return out


def rules(x, new, old, draws=4000):
    d = ((x[new] - x.y) ** 2 - (x[old] - x.y) ** 2).groupby(x.lg).agg(["sum", "size"]).values; i = np.random.default_rng(163).integers(0, len(d), (draws, len(d))); z = d[i].sum(1); hi = np.percentile(z[:, 0] / z[:, 1], 50 + CLEAR / 2)
    by = [((v[new] - v.y) ** 2).mean() < ((v.C - v.y) ** 2).mean() for _, v in x.groupby("s")]; off = [b for b in bands(x, new, 400 if draws < 4000 else 2000) if b[3]]
    return dict(a=bool(hi < 0), b=sum(by) >= 4, c=not off, hi=hi, n=sum(by), off=off)


def drawn(g, c, r):
    """one champion a league, by the chances in column c"""
    g = g.sort_values("lg", kind="stable"); t = g.groupby("lg")[c].transform("sum"); cum = g.groupby("lg")[c].cumsum() / t; u = g.lg.map(dict(zip(g.lg.unique(), r.random(g.lg.nunique())))); return g.assign(y=((cum >= u) & (cum - g[c] / t < u)).astype(int))


def power(d, m, times=40):
    r = np.random.default_rng(163); L = d.lg.unique(); by = {k: v for k, v in d.groupby("lg")}
    for page, (new, old) in PAIR.items():
        for c, t in ((new, "the new chances"), (old, "the page's own"), ("C", "a coin")):
            o = []
            for _ in range(times): pick = r.choice(L, m, replace=m > len(L)) if m else L; o.append(rules(drawn(pd.concat([by[l].assign(lg=i) for i, l in enumerate(pick)], ignore_index=True), c, r), new, old, 400))
            print(f"  {page}, {m or len(L)} leagues, champions from {t}: passes {sum(v['a'] and v['b'] and v['c'] for v in o)} of {times} ((a) {sum(v['a'] for v in o)}, (b) {sum(v['b'] for v in o)}, (c) {sum(v['c'] for v in o)})", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--look", "--made", "--power", "--trial", "--test"): sys.exit(__doc__)
    d = pd.concat([pd.read_json(a, lines=True).assign(f=i) for i, a in enumerate(sys.argv[1].split(","))], ignore_index=True); d["lg"] = d.f * 100000 + d.lg; assert d.groupby("lg").champ.sum().eq(1).all(), "a league without one champion"
    if sys.argv[2] == "--made":
        r = np.random.default_rng(163); print(stamp(__file__))
        for c in ("D", "E", "C"):
            g = d.sort_values("lg", kind="stable"); u = g.drop_duplicates("lg").set_index("lg").s * 0 + r.random(g.lg.nunique()); cum = g.groupby("lg")[c].cumsum() / g.groupby("lg")[c].transform("sum"); win = (cum >= g.lg.map(u)) & ((cum - g[c] / g.groupby("lg")[c].transform("sum")) < g.lg.map(u)); x = g.assign(y=win.astype(int)); assert x.groupby("lg").y.sum().eq(1).all()
            print(f"champions drawn from {nm(c)}: Brier " + ", ".join(f"{nm(k)} {((x[k] - x.y) ** 2).mean():.5f}" for k in ("C", "D", "E", "X1", "X0.6")))
    elif sys.argv[2] == "--power": print(stamp(__file__)); power(d[d.kind == "same"], 1100)
    elif sys.argv[2] == "--trial": print(stamp(__file__)); power(d, 0)
    elif sys.argv[2] == "--test":
        if d.lg.nunique() < LEAST: sys.exit(f"{d.lg.nunique()} leagues, fewer than {LEAST}: no run")
        with once(os.path.join(HERE, "out", f"run_{os.environ.get('PAGE', 'dynasty')}.txt")):
            print(stamp(__file__)); d["y"] = d.champ; L = d.drop_duplicates("lg"); print(f"{len(L)} new {os.environ.get('PAGE', 'dynasty')} league seasons of 10 to 14 teams without divisions, {len(d)} teams in the playoffs; " + " ".join(f"{s}:{n}" for s, n in L.groupby("s").size().items()))
            for page, (new, old) in PAIR.items():
                o, g, h = rules(d, new, old), gap(d, new, old), gap(d, new, "C"); B = lambda c: ((d[c] - d.y) ** 2).mean()
                print(f"\n{page.upper()}. Brier score: a coin {B('C'):.5f}, the page as it is {B(old):.5f}, new {B(new):.5f} | new less the page {g[0]:+.5f} [95% {g[1]:+.5f}, {g[2]:+.5f}] | new less the coin {h[0]:+.5f} [{h[1]:+.5f}, {h[2]:+.5f}]")
                print("  by season, new less the page: " + " ".join(f"{s} {((v[new] - v.y) ** 2 - (v[old] - v.y) ** 2).mean():+.5f}" for s, v in d.groupby("s")) + " | new less the coin: " + " ".join(f"{s} {((v[new] - v.y) ** 2 - (v.C - v.y) ** 2).mean():+.5f}" for s, v in d.groupby("s")))
                for c, t in ((old, "the page as it is"), (new, "new")): print(f"  {t}, said / did (teams): " + "; ".join(f"{100 * a:.0f} / {100 * y:.0f} ({n}{', surely off' if f else ''})" for a, y, n, f in bands(d, c)))
                print(f"  (a) closer than the page, {CLEAR}% range under 0 {o['a']} (its upper end {o['hi']:+.5f}) | (b) better than a coin in {o['n']} of 5 seasons {o['b']} | (c) no band surely off {o['c']} -> {'PASS' if o['a'] and o['b'] and o['c'] else 'no pass'}")
    else:
        with once(os.path.join(HERE, "out", "look.txt")):
            print(stamp(__file__)); d["y"] = d.champ; tell("10 to 14 teams, no divisions", d[d.kind == "same"]); tell("15 to 32 teams, or divisions", d[d.kind != "same"]); tell("All", d)
