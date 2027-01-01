#!/usr/bin/env python3
"""J161 (PLAN.md): a title chance that runs true. usage: python3 lab.py CHANCES.jsonl[,...] {--fit|--power} | SAME.jsonl[,...] OTHER.jsonl[,...] {--trial|--run}
--fit: J159's leagues (read already), every option of run.mjs: which one is kept, and how often another season's leagues would pick it. --power: made-up champions on those, for sets of other sizes. --trial: the same on the new leagues.
--run: what really happened there, once; out/run.txt"""
import importlib.util, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.join(HERE, ".."); sys.path.insert(0, BT); from stamp import stamp; from season_final import once
sp = importlib.util.spec_from_file_location("t", os.path.join(BT, "title_odds", "lab.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
OPT = [tuple(map(float, o.split(","))) for o in os.environ.get("OPT", "1,0;.9,0;.8,0;.7,0;.6,0;.5,0;.4,0;1,.5;1,1;1,1.5;1,2").split(";")]
KEPT, WITHOUT = .6, {2021: .6, 2022: .7, 2023: .7, 2024: .5, 2025: .6}      # N349: the page's number, and the one picked by log loss on J159's leagues of the four other seasons (out/fit.txt): a season is graded with a number that never saw it
LEAST, MANY, CLEAR = 500, .25, 95      # N349
name = lambda o: f"edge x {o[0]:g}" if not o[1] else f"one more draw x {o[1]:g}"


def read(a):
    d = pd.concat([pd.read_json(x, lines=True) for x in a.split(",")], ignore_index=True); W = np.stack(d.pop("w").values); d["made"] = d.champ; return d, W


def fit(d, W):
    y, s = d.made.values, d.s.values; E = (W - y[:, None]) ** 2; P = np.clip(W, 1 / 4000, 1 - 1 / 4000); LL = -(y[:, None] * np.log(P) + (1 - y[:, None]) * np.log(1 - P)); R = (d.tR.values - y) ** 2
    print(f"{d.lg.nunique()} league seasons, {len(d)} team-weeks. Records alone {R.mean():.5f}"); big = W[:, 0] >= .25
    for j, o in enumerate(OPT):
        b = pd.DataFrame(dict(q=pd.cut(W[:, j], T.EDGE), c=W[:, j], y=y)).groupby("q", observed=True).agg(c=("c", "mean"), y=("y", "mean"), n=("y", "size")); print(f"  {name(o):22s} Brier {E[:, j].mean():.5f}, log loss {LL[:, j].mean():.5f} | the chances the page puts at 25% or more: said {100 * W[big, j].mean():.1f}, did {100 * y[big].mean():.1f} | " + "; ".join(f"{100 * r.c:.0f}/{100 * r.y:.0f} ({int(r.n)})" for r in b.itertuples()))
    for nm, L in (("Brier", E), ("log loss", LL)):
        print(f"  best by {nm}: {name(OPT[L.mean(0).argmin()])}; leaving one season out: " + ", ".join(f"{k} {name(OPT[L[s != k].mean(0).argmin()])}" for k in sorted(set(s))))
    g = np.random.default_rng(161); ids, ix = np.unique(d.lg, return_inverse=True); S = np.stack([np.bincount(ix, LL[:, j], len(ids)) for j in range(len(OPT))], 1); pick = [S[g.integers(0, len(ids), len(ids))].sum(0).argmin() for _ in range(2000)]; print("  redrawing leagues, picked by log loss: " + ", ".join(f"{name(OPT[j])} {100 * pick.count(j) / 2000:.0f}%" for j in range(len(OPT)) if pick.count(j)))


def grade(d, W, K=None):
    """title_odds/lab.py's rows: N the mended chance (K, or each season's own), D the page's as it is, R the records alone"""
    at = {o[0]: j for j, o in enumerate(OPT) if not o[1]}; j = d.s.map(lambda s: at[K or WITHOUT[s]]).values; c = dict(tN=W[np.arange(len(d)), j], tD=W[:, at[1]]); return d.assign(**c, N=c["tN"], D=c["tD"], R=d.tR, bN=c["tN"], bD=c["tD"], bR=d.tR, byes=1, seed=0)


def look(x, draws=4000):
    o = T.look(x, draws); v = ((x.N - x.made) ** 2 - (x.D - x.made) ** 2).groupby(x.lg).agg(["sum", "size"]).values; i = np.random.default_rng(11).integers(0, len(v), (draws, len(v))); z = v[i].sum(1); o["hi"] = float(np.percentile(z[:, 0] / z[:, 1], CLEAR)); o["rules"].append(o["hi"] < 0); o["ok"] = all(o["rules"]); return o


def power(x, m, times=40):
    r = np.random.default_rng(161); L = x.lg.unique(); by = {k: y for k, y in x.groupby("lg")}; out = {c: [] for c in "NDR"}
    for _ in range(times):
        pick = r.choice(L, m, replace=m > len(L)); z = pd.concat([by[l].assign(lg=i) for i, l in enumerate(pick)], ignore_index=True)
        for c in "NDR": y = T.drawn(z, c, r) if c != "R" else z.assign(champ=(r.random(len(z)) < z.R).astype(int)); out[c].append(look(y.assign(made=y.champ), 300))
    for c, nm in (("N", "the mended chances"), ("D", "the page's chances as they are"), ("R", "the records' own")): o = out[c]; print(f"  {m} leagues, champions drawn from {nm}: passes {sum(v['ok'] for v in o)} of {times} ((a) {sum(v['rules'][0] for v in o)}, (b) {sum(v['rules'][1] for v in o)}, (c) {sum(v['rules'][2] for v in o)}, (d) {sum(v['rules'][3] for v in o)})", flush=True)


def line(x, nm):
    B = lambda c: ((x[c] - x.made) ** 2).mean(); big = x.D >= MANY; r, o = T.O.gap(x, "N", "R", 4000), T.O.gap(x, "N", "D", 4000)
    print(f"  {nm}: {x.lg.nunique()} leagues, {len(x)} team-weeks. Brier score: records {B('R'):.5f}, the page as it is {B('D'):.5f}, mended {B('N'):.5f} | less records {r[0]:+.5f} [95% {r[1]:+.5f}, {r[2]:+.5f}] | less the page {o[0]:+.5f} [{o[1]:+.5f}, {o[2]:+.5f}] | the chances the page puts at {100 * MANY:.0f}% or more ({big.sum()}): page {100 * x.D[big].mean():.1f}, mended {100 * x.N[big].mean():.1f}, came {100 * x.made[big].mean():.1f}")


def tell(nm, d, W):
    x = grade(d, W); L = x.drop_duplicates("lg"); print(f"\n{nm}. {len(L)} league seasons, " + " ".join(f"{s}:{n}" for s, n in L.groupby("s").size().items()) + "; teams " + " ".join(f"{s}:{n}" for s, n in L.groupby("n").size().items()) + f"; with divisions {int(L.divs.sum())}; two-week finals {(L.type == 1).sum()}, two weeks a round {(L.type == 2).sum()}, reseeded {L.reseed.sum()}")
    if len(L) < LEAST: print(f"fewer than {LEAST}: no run"); return
    o = look(x); line(x, "each season with the number picked without it"); line(grade(d, W, KEPT), f"every season with {KEPT:g}"); print("  by season, less records: " + " ".join(f"{s} {v:+.5f}" for s, v in o["s"].items()) + " | less the page: " + " ".join(f"{s} {((y.N - y.made) ** 2 - (y.D - y.made) ** 2).mean():+.5f}" for s, y in x.groupby("s")))
    for c, z in (("D", "the page as it is"), ("N", "mended")): print(f"  {z}, said / did (team-weeks): " + "; ".join(f"{100 * y.said:.0f} / {100 * y.did:.0f} ({y.n})" for y in T.bands(x, c).itertuples()) + " | surely 4 points off or more: " + (", ".join(f"said {100 * a:.0f}, did {100 * b:.0f}" for a, b in T.wrong(x, c, 4000)) or "none"))
    print(f"  (a) under the records, range under 0 {o['rules'][0]} | (b) {int((o['s'] < 0).sum())} of 5 seasons {o['rules'][1]} | (c) no band surely off {o['rules'][2]} | (d) closer than the page as it is, 90% range under 0 {o['rules'][3]} (its upper end {o['hi']:+.5f}) -> {'PASSES' if o['ok'] else 'no pass'}")
    for k, y in x.groupby("k"): line(y, f"after Week {k}")
    if x.kind.nunique() > 1 or x.kind.iloc[0] != "same":
        for k, y in (("15 to 23 teams", x[(x.n > 14) & (x.n < 24)]), ("24 to 32 teams", x[x.n >= 24]), ("10 to 14 teams in divisions", x[x.kind == "div"])): line(y, k)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or sys.argv[-1] not in (("--fit", "--power") if len(sys.argv) == 3 else ("--trial", "--run")): sys.exit(__doc__)
    S = [read(a) for a in sys.argv[1:-1]]
    if sys.argv[-1] == "--fit": print(stamp(__file__)); fit(*S[0])
    elif sys.argv[-1] in ("--power", "--trial"):
        print(stamp(__file__))
        for nm, (d, W) in zip(("The same kind", "The other kinds"), S):
            print(nm); x = grade(d, W)
            for m in ([500, 750, 1000] if sys.argv[-1] == "--power" else [d.lg.nunique()]): power(x, m, int(os.environ.get("TIMES", 40)))
    else:
        with once(os.path.join(HERE, "out", "run.txt")):
            print(stamp(__file__))
            for nm, (d, W) in zip(("THE SAME KIND (10 to 14 teams, no divisions)", "THE OTHER KINDS (15 to 32 teams; 10 to 14 in divisions)"), S): tell(nm, d, W)
