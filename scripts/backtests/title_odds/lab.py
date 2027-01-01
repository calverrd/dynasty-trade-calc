#!/usr/bin/env python3
"""J159 (PLAN.md): are the League tab's title and bye chances true, and better than the records alone? usage: python3 lab.py CHANCES.jsonl[,...] {--power|--trial|--run}
--power: made-up champions only, on leagues whose titles were never read: how often a set of so many leagues would pass. --trial: the same on the set to be scored. --run: what really happened, once; out/run.txt"""
import importlib.util, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.join(HERE, ".."); sys.path.insert(0, BT); from stamp import stamp; from season_final import once
LEAST, NEED, BAND, FAR, SURE = 500, 4, 300, .04, 99      # N347
sp = importlib.util.spec_from_file_location("one", os.path.join(BT, "one_odds", "lab.py")); O = importlib.util.module_from_spec(sp); sp.loader.exec_module(O)
EDGE = [-.01, .02, .05, .1, .15, .2, .3, .4, .6, 1]; ASK = {"t": "TITLE", "b": "BYE"}


def view(d, q):
    """one question's rows: N, D, R and made"""
    x = d if q == "t" else d[d.byes > 0]; return x.assign(N=x[q + "N"], D=x[q + "D"], R=x[q + "R"], made=x.champ if q == "t" else (x.seed <= x.byes).astype(int))


def bands(d, c): return d.assign(b=pd.cut(d[c], EDGE)).groupby("b", observed=True).agg(said=(c, "mean"), did=("made", "mean"), n=("made", "size"))


def wrong(d, c, draws):
    """the bands of c with BAND rows or more that are FAR or more off and whose SURE% range, redrawing leagues, leaves no gap out: [(said, did)]"""
    out = []; x = d.assign(b=pd.cut(d[c], EDGE), e=d.made - d[c]); i = np.random.default_rng(7).integers(0, d.lg.nunique(), (draws, d.lg.nunique())); ix = {l: k for k, l in enumerate(d.lg.unique())}
    for _, y in x.groupby("b", observed=True):
        if len(y) < BAND or abs(y.e.mean()) < FAR: continue
        z = np.zeros((len(ix), 2)); g = y.groupby("lg").e.agg(["sum", "count"]); z[[ix[l] for l in g.index]] = g.values; v = z[i].sum(1); lo, hi = np.percentile(v[:, 0] / np.maximum(v[:, 1], 1), [(100 - SURE) / 2, (100 + SURE) / 2])
        if lo > 0 or hi < 0: out.append((y[c].mean(), y.made.mean()))
    return out


def look(d, draws=4000):
    r, o = O.gap(d, "N", "R", draws), O.gap(d, "N", "D", draws); s = d.groupby("s").apply(lambda x: ((x.N - x.made) ** 2 - (x.R - x.made) ** 2).mean(), include_groups=False); bad = wrong(d, "N", max(draws, 1000))
    rules = [bool(r[2] < 0), int((s < 0).sum()) >= NEED, not bad]; return dict(r=r, o=o, s=s, bad=bad, rules=rules, ok=all(rules), harm=bool(o[1] > 0))


def drawn(d, c, r):
    """a champion for every league, and its teams with a bye, drawn so that each team comes up exactly as often as c says after its last week here (systematic draws over the league's teams in a new order)"""
    z = d[d.k == d.groupby("lg").k.transform("max")]; u = z[["lg", "t", "byes"]].assign(o=r.random(len(z)), a=z["t" + c].values, b=z["b" + c].values).sort_values(["lg", "o"]); g = u.groupby("lg")
    for q, m in (("a", 1), ("b", u.byes)): x = u[q] * m / g[q].transform("sum").clip(lower=1e-9); hi = x.groupby(u.lg).cumsum(); at = u.lg.map(pd.Series(r.random(len(g)), index=list(g.groups))); u["in" + q] = (np.floor(hi - at + 1e-12) > np.floor(hi - x - at + 1e-12)).astype(int)
    return d.drop(columns=["champ", "seed"]).merge(u.assign(champ=u.ina, seed=np.where(u.inb == 1, 1, 99))[["lg", "t", "champ", "seed"]], on=["lg", "t"])


def power(d, sizes, times=40):
    r = np.random.default_rng(159); L = d.lg.unique(); by = {k: x for k, x in d.groupby("lg")}
    for m in sizes:
        out = {(q, c): [] for q in ASK for c in "NDR"}
        for _ in range(times):
            pick = r.choice(L, m, replace=m > len(L)); x = pd.concat([by[l].assign(lg=i) for i, l in enumerate(pick)], ignore_index=True)
            for c in "NDR":
                y = drawn(x, c, r) if c != "R" else x
                for q in ASK: v = view(y, q); out[q, c].append(look(v if c != "R" else v.assign(made=(r.random(len(v)) < v.R).astype(int)), 300))      # from the records: each week's rows on their own, since the table after Week 12 holds what the lineups foresaw in Week 4
        for q in ASK: print(f"{ASK[q]}, {m} leagues: drawn from the lineups' chances it passes {sum(o['ok'] for o in out[q, 'N'])} of {times} (range under 0 {sum(o['rules'][0] for o in out[q, 'N'])}, bands true {sum(o['rules'][2] for o in out[q, 'N'])}), said worse than the older weights {sum(o['harm'] for o in out[q, 'N'])}; drawn from the older weights' {sum(o['ok'] for o in out[q, 'D'])}, worse {sum(o['harm'] for o in out[q, 'D'])}; each week drawn from the records' own chances {sum(o['ok'] for o in out[q, 'R'])}", flush=True)


def tell(d):
    L = d.drop_duplicates("lg"); print(f"{len(L)} league seasons, " + " ".join(f"{s}:{n}" for s, n in L.groupby("s").size().items()) + "; teams " + " ".join(f"{s}:{n}" for s, n in L.groupby("n").size().items()) + "; in the playoffs " + " ".join(f"{s}:{n}" for s, n in L.groupby("p").size().items()) + f"; two-week finals {(L.type == 1).sum()}, two weeks a round {(L.type == 2).sum()}, reseeded {L.reseed.sum()}")
    f = d[d.k == d.groupby("lg").k.transform("max")]; off = f.groupby("lg").apply(lambda x: set(x.t[x.seed <= x.p]) != set(x.t[x.inb == 1]), include_groups=False); by = f[f.byes > 0].groupby("lg").apply(lambda x: set(x.t[x.seed <= x.byes]) != set(x.t[x.rest == 1]), include_groups=False); print(f"the bracket has other teams than the top of the table in {off.sum()} leagues, other byes in {by.sum()} of {len(by)}; the champion wasn't in the table's playoff places in {int((f[f.champ == 1].seed > f[f.champ == 1].p).sum())}")
    if len(L) < LEAST: print(f"fewer than {LEAST}: no run"); return
    for q, nm in ASK.items():
        x = view(d, q); o = look(x); B = lambda c, y=x: ((y[c] - y.made) ** 2).mean(); flat = ((x.made.mean() - x.made) ** 2).mean()
        print(f"\n{nm}. {x.lg.nunique()} leagues, {len(x)} team-weeks. Brier score: the same chance for all {flat:.4f}, records alone {B('R'):.4f}, the older weights {B('D'):.4f}, the lineups {B('N'):.4f}: {100 * (1 - B('N') / B('R')):+.1f}% over records alone (the older weights {100 * (1 - B('D') / B('R')):+.1f}%)")
        print(f"  the lineups less records alone {o['r'][0]:+.5f} [95% {o['r'][1]:+.5f}, {o['r'][2]:+.5f}] | by season " + " ".join(f"{s} {v:+.5f}" for s, v in o["s"].items()) + f" | less the older weights {o['o'][0]:+.5f} [{o['o'][1]:+.5f}, {o['o'][2]:+.5f}]"); print("  after Week: " + "; ".join(f"{k} records {B('R', y):.4f} older {B('D', y):.4f} lineups {B('N', y):.4f}" for k, y in x.groupby("k")))
        for c, z in (("D", "the older weights"), ("N", "the lineups")): print(f"  {z}, said / did (team-weeks): " + "; ".join(f"{100 * y.said:.0f} / {100 * y.did:.0f} ({y.n})" for y in bands(x, c).itertuples()))
        print(f"  (a) range under 0 {o['rules'][0]} | (b) {int((o['s'] < 0).sum())} of 5 seasons {o['rules'][1]} | (c) bands surely 4 points off or more: {', '.join(f'said {100 * a:.0f}, did {100 * b:.0f}' for a, b in o['bad']) or 'none'} {o['rules'][2]} -> {'PASSES' if o['ok'] else 'no pass'}" + (" | WORSE than the older weights" if o["harm"] else ""))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--power", "--trial", "--run"): sys.exit(__doc__)
    d = pd.concat([pd.read_json(x, lines=True) for x in sys.argv[1].split(",")], ignore_index=True)
    if sys.argv[2] == "--power": print(stamp(__file__)); power(d, [int(x) for x in os.environ.get("SIZES", "500,800,1100").split(",")], int(os.environ.get("TIMES", 40)))
    elif sys.argv[2] == "--trial": print(stamp(__file__)); power(d, [d.lg.nunique()])
    else:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); tell(d)
