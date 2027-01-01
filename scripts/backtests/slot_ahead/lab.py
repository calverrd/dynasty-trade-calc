#!/usr/bin/env python3
"""J146 (PLAN.md): the price of a team's next first during the season: today's place in the standings, or the played-out season's average place. usage: python3 lab.py SLOTS.jsonl {--trial|--run}      (after slots.mjs)
--trial: made-up finishes that should not pass, and ones that should. --run: where the picks really landed, once; out/run.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
NEED, DRAWS, LOOKS = 4, 4000, {"A, after Weeks 4 to 12": (4, 99), "B, after Weeks 1 to 3": (1, 3)}      # N334


def load(f):
    d = pd.concat([pd.read_json(x, lines=True) for x in f.split(",")], ignore_index=True)
    for c in "SAFT": d[c + "1"], d[c + "2"] = d[c].str[0].astype(float), d[c].str[1].astype(float)
    return d


def gap(d, a, b, draws=DRAWS):
    """squared error of a less that of b, in points squared, and its 95% range drawing leagues"""
    x = ((d[a] - d.T1) ** 2 - (d[b] - d.T1) ** 2).groupby(d.lg).agg(["sum", "count"]).values; v = x[np.random.default_rng(7).integers(0, len(x), (draws, len(x)))].sum(1); return x[:, 0].sum() / x[:, 1].sum(), *np.percentile(v[:, 0] / v[:, 1], [2.5, 97.5])


def look(d, draws=DRAWS):
    by = lambda c: d.assign(x=(d.A1 - d.T1) ** 2 - (d.S1 - d.T1) ** 2).groupby(c).x.mean(); g, f, s, k = gap(d, "A1", "S1", draws), gap(d, "A1", "F1", draws), by("s"), by("k")
    rules = [g[2] < 0, int((s < 0).sum()) >= NEED, f[2] < 0, bool((k < 0).all())]; return dict(g=g, f=f, s=s, k=k, rules=rules, ok=all(rules))


rms = lambda d, c, r=1: np.sqrt(((d[f"{c}{r}"] - d[f"T{r}"]) ** 2).mean())


def main(f, real):
    D = load(f); print(f"{len(D)} team-weeks of {D.lg.nunique()} leagues, seasons " + " ".join(f"{s}:{x.lg.nunique()}" for s, x in D.groupby("s")) + "; 2027 picks at KTC's superflex prices of Dec 24 2026")
    for nm, (a, b) in LOOKS.items():
        d = D[D.k.between(a, b)].copy()
        if not real:
            r = np.random.default_rng(1); mix = lambda: d.groupby(["lg", "k"]).T1.transform(lambda x: r.permutation(x.values)); near = (d.A1 + r.normal(0, 400, len(d)))
            print(f"trial {nm}: where the standings stand passes {look(d.assign(T1=d.S1), 400)['ok']}, a finish drawn by lot passes {sum(look(d.assign(T1=mix()), 400)['ok'] for _ in range(20))} of 20, a finish around the played-out place passes {look(d.assign(T1=near), 400)['ok']}"); continue
        o = look(d); t = o["s"].std(ddof=1) / np.sqrt(len(o["s"])) * 2.776
        print(f"\nLOOK {nm} ({len(d)} team-weeks). How far off a first's price is (root mean squared, points): the standings' slot {rms(d, 'S'):.0f}, one average price {rms(d, 'F'):.0f}, the played-out place {rms(d, 'A'):.0f}")
        for c, w in (("g", "the standings"), ("f", "one average price")): print(f"  against {w}: {o[c][0]:+,.0f} [{o[c][1]:+,.0f}, {o[c][2]:+,.0f}]")
        print("  by season " + " ".join(f"{k} {v:+,.0f}" for k, v in o["s"].items()) + f" | the five seasons alone [{o['s'].mean() - t:+,.0f}, {o['s'].mean() + t:+,.0f}]")
        print("  by week, points off (standings / average / played out): " + "; ".join(f"{k}: {rms(x, 'S'):.0f} / {rms(x, 'F'):.0f} / {rms(x, 'A'):.0f}" for k, x in d.groupby("k")))
        print(f"  places missed by, on average: standings {(d.now - d.fin).abs().mean():.2f}, played out {(d.exp - d.fin).abs().mean():.2f} | a second's price: {rms(d, 'S', 2):.0f} / {rms(d, 'F', 2):.0f} / {rms(d, 'A', 2):.0f}")
        q = d.assign(b=np.ceil(3 * d.now / d.n).astype(int)).groupby("b")[["S1", "A1", "T1"]].mean(); print("  by third of the standings (worst first), price today / played out / where it landed: " + "; ".join(" / ".join(f"{v:,.0f}" for v in x) for x in q.values))
        w = d[d.now == 1]; print(f"  the last-placed team ({len(w)}): priced {w.S1.mean():,.0f}, played out {w.A1.mean():,.0f}, landed {w.T1.mean():,.0f}; still last at the end {100 * (w.fin == 1).mean():.0f}%")
        b = d.assign(x=pd.qcut(d.A1, 5, labels=False)).groupby("x")[["A1", "T1"]].mean(); print("  the played-out price in fifths, said / was: " + "; ".join(f"{x.A1:,.0f} / {x.T1:,.0f}" for x in b.itertuples()))
        print(f"  (a) better than the standings, its range under 0: {o['rules'][0]} | (b) {int((o['s'] < 0).sum())} of {len(o['s'])} seasons: {o['rules'][1]} | (c) better than one average price: {o['rules'][2]} | (d) better at every week: {o['rules'][3]} -> {'PASSES' if o['ok'] else 'no pass'}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--trial", "--run"): sys.exit(__doc__)
    if sys.argv[2] == "--trial": print(stamp(__file__)); main(sys.argv[1], False)
    else:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); main(sys.argv[1], True)
