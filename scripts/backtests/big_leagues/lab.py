#!/usr/bin/env python3
"""J158 (PLAN.md): the lineups in the League tab's odds, and this year's first by its chances, in leagues of 15 or more teams and in leagues with divisions. usage: python3 lab.py LEAGUES.json.gz ODDS.jsonl[,...] PRICES.jsonl[,...] {--trial|--run}
--trial: made-up finishes only. --run: what really happened, once; out/run.txt"""
import collections, gzip, importlib.util, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.join(HERE, ".."); sys.path.insert(0, BT); from stamp import stamp; from season_final import once
LEAST, SIZE, CLEAR, MOST = 150, 30, 10, 32      # N346
KINDS = {"big": "15 or more teams", "div": "10 to 14 teams, with divisions"}; SIZES = [(15, 16), (17, 23), (24, 32)]


def lab(d):
    sp = importlib.util.spec_from_file_location("lab_" + d, os.path.join(BT, d, "lab.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


O, F = lab("one_odds"), lab("first_chance")


def odds(d, draws=4000):
    """one_odds' look; here (a) is the range under 0 alone, as in J149. 'harm': the range lies above 0"""
    o = O.look(d, draws); r = [bool(o["g"][2] < 0), *map(bool, o["rules"][1:])]; return dict(o, rules=r, ok=all(r), harm=bool(o["g"][1] > 0))


def prices(d, draws=4000):
    """first_chance's look with (f): closer than the page's price in every size of league with enough of them"""
    o = F.look(d, draws); z = {f"{a}-{b}": x for a, b in SIZES for x in [d[d.n.between(a, b)]] if x.lg.nunique() >= SIZE}; sz = {k: (x.lg.nunique(), F.rms(x, "S"), F.rms(x, "E")) for k, x in z.items()}
    return dict(o, sizes=sz, rules=[*o["rules"], all(e < s for _, s, e in sz.values())], ok=o["ok"] and all(e < s for _, s, e in sz.values()))


def fields(L):
    """who was in a division league's bracket: the top of the overall table, or every division's best and then the rest by record. Share of leagues told exactly, where the two rules differ"""
    out = []
    for g in L:
        if not g["div"] or not g["field"] or len(g["field"]) != g["p"]: continue
        w, pf = collections.Counter(), collections.Counter()
        for wk in g["weeks"]:
            by = collections.defaultdict(list); s = sorted(t[2] for t in wk); mid = (s[len(s) // 2] + s[(len(s) - 1) // 2]) / 2
            for t in wk: by[t[1]].append(t); pf[t[0]] += t[2]; w[t[0]] += (g["median"] and ((t[2] > mid) + .5 * (t[2] == mid)))
            for x in by.values():
                if len(x) == 2: a, b = x; w[a[0]] += (a[2] > b[2]) + .5 * (a[2] == b[2]); w[b[0]] += (b[2] > a[2]) + .5 * (a[2] == b[2])
        tab = sorted(range(g["n"]), key=lambda t: (-w[t], -pf[t])); top = set(tab[:g["p"]]); best = {}
        for t in tab: best.setdefault(g["div"][t], t)
        if len(best) > g["p"]: continue
        first = set(best.values()); win = first | set([t for t in tab if t not in first][:g["p"] - len(first)]); f = set(g["field"]); out.append(dict(s=g["season"], kind=g["kind"], divs=g["divs"], differ=top != win, top=top == f, win=win == f, top_off=len(f - top), win_off=len(f - win)))
    return pd.DataFrame(out)


def trial(d, t):
    r = np.random.default_rng(1)
    for k, nm in KINDS.items():
        x, y = d[d.kind == k], t[t.kind == k]
        if x.lg.nunique() < LEAST: print(nm, "too few leagues:", x.lg.nunique()); continue
        for c in ("N", "D"): a = [odds(x.assign(made=(r.random(len(x)) < x[c]).astype(int)), 400) for _ in range(25)]; print(f"{nm}, {x.lg.nunique()} leagues: outcomes drawn from {'the lineups' if c == 'N' else 'the older weights'}' own chances: passes {sum(o['ok'] for o in a)} of 25, harm {sum(o['harm'] for o in a)}")
        W = y.groupby(["n", "fin"])["T"].first(); wor = lambda q, f: q.assign(fin=f, T=[W[n, z] for n, z in zip(q.n, f)]); order = lambda q, key: q.assign(z=key).groupby(["lg", "k"]).z.rank(method="first").astype(int).values
        for lk, (a, b) in F.LOOKS.items():
            q = y[y.k.between(a, b)].copy(); cs = np.cumsum(np.stack([np.pad(v, (0, MOST - len(v))) for v in q["at"]]), 1); like = [prices(wor(q, np.minimum((r.random((len(q), 1)) * cs[:, -1:] > cs).sum(1) + 1, q.n.values)), 400) for _ in range(5)]
            print(f"  a first, {lk}: a finish drawn from the played-out seasons passes {sum(o['ok'] for o in like)} of 5 ({', '.join('%.0f%%' % o['near'] for o in like)} closer); one equal to the standings {prices(wor(q, q.now.values), 400)['ok']}; one drawn by lot {sum(prices(wor(q, order(q, r.random(len(q)))), 400)['ok'] for _ in range(10))} of 10")


def tell(L, d, t):
    B = lambda c, x: ((x[c] - x.made) ** 2).mean()
    for k, nm in KINDS.items():
        x, y = d[d.kind == k], t[t.kind == k]; n = x.lg.nunique(); print(f"\n===== {nm}: {n} league seasons, " + " ".join(f"{s}:{q.lg.nunique()}" for s, q in x.groupby("s")) + "; teams " + " ".join(f"{s}:{q.lg.nunique()}" for s, q in x.groupby("n")) + f"; {x[x.divs > 1].lg.nunique()} with divisions")
        if n < LEAST: print(f"  fewer than {LEAST}: no run"); continue
        o = odds(x); print("ODDS. Brier score of finishing in the playoff places, after Weeks " + " ".join(map(str, sorted(x.k.unique()))) + f", {len(x)} team-weeks: " + ", ".join(f"{z} {B(c, x):.4f}" for c, z in (("R", "records alone"), ("D0", "the older weights without the lineup"), ("D", "the older weights"), ("N", "the lineups"))))
        print(f"  the lineups less the older weights {o['g'][0]:+.4f} [{o['g'][1]:+.4f}, {o['g'][2]:+.4f}], {100 * o['g'][0] / B('D', x):+.1f}% | by season " + " ".join(f"{s} {v:+.4f}" for s, v in o["s"].items()) + f" | less the older weights without lineups {o['g0'][0]:+.4f} [{o['g0'][1]:+.4f}, {o['g0'][2]:+.4f}]")
        print("  by size: " + "; ".join(f"{a}-{b} teams ({q.lg.nunique()}) older {B('D', q):.4f} lineups {B('N', q):.4f}" for a, b in ((10, 14), *SIZES) for q in [x[x.n.between(a, b)]] if len(q)) + " | with divisions / without: " + "; ".join(f"({q.lg.nunique()}) older {B('D', q):.4f} lineups {B('N', q):.4f}" for q in (x[x.divs > 1], x[x.divs < 2]) if len(q)))
        for c, z in (("D", "the older weights"), ("N", "the lineups")): print(f"  {z}, said / did (team-weeks): " + "; ".join(f"{100 * q.said:.0f} / {100 * q.did:.0f} ({q.n})" for q in O.bands(x, c).itertuples()))
        print(f"  (a) range under 0 {o['rules'][0]} | (b) {int((o['s'] < 0).sum())} of 5 seasons {o['rules'][1]} | (c) furthest band {100 * o['far']:.1f} points {o['rules'][2]} | (d) better than without lineups {o['rules'][3]} -> {'PASSES' if o['ok'] else 'HARM' if o['harm'] else 'no pass, no harm'}")
        for lk, (a, b) in F.LOOKS.items():
            q = y[y.k.between(a, b)]; o = prices(q); print(f"A FIRST, {lk}. Off by, root mean squared points: today {F.rms(q, 'S'):.0f}, the standings with the 1.01 at its own price {F.rms(q, 'L'):.0f}, the played-out place {F.rms(q, 'A'):.0f}, by the chances {F.rms(q, 'E'):.0f} ({o['near']:.1f}% closer than today)")
            print("  against today {:+,.0f} [{:+,.0f}, {:+,.0f}]".format(*o["g"]) + "; the standings with the 1.01 at its own price {:+,.0f} [{:+,.0f}, {:+,.0f}]".format(*o["l"]) + "; the played-out place {:+,.0f} [{:+,.0f}, {:+,.0f}]".format(*o["a"]) + " | by season " + " ".join(f"{s} {v:+,.0f}" for s, v in o["s"].items()) + " | by size, today / chances: " + "; ".join(f"{s} ({m}) {u:.0f} / {v:.0f}" for s, (m, u, v) in o["sizes"].items()))
            p = q["at"].str[0]; print("  chance of finishing last, said / happened (rows): " + "; ".join(f"{100 * p[m].mean():.0f} / {100 * (q.fin[m] == 1).mean():.0f} ({m.sum()})" for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .5), (.5, .75), (.75, 1.01)) for m in [(p >= lo) & (p < hi)] if m.any()))
            print(f"  (a) range under 0, (b) 4 of 5 seasons, (c) under both of those, (d) every week, (e) 5% closer, (f) every size: {o['rules']} -> {'PASSES' if o['ok'] else 'no pass'}")
    f = fields(L); q = f[f.differ]; s = q.groupby("s")[["top", "win"]].mean(); up = s.win - s.top; ok = len(q) >= SIZE and 100 * (q.win.mean() - q.top.mean()) >= CLEAR and (up > 0).sum() >= 4
    print(f"\n===== WHO IS IN A DIVISION LEAGUE'S BRACKET: {len(f)} league seasons with their divisions and bracket; told exactly by the overall table {100 * f.top.mean():.0f}%, by every division's best first {100 * f.win.mean():.0f}%")
    print(f"  the two rules differ in {len(q)}: the overall table is right in {q.top.sum()}, division winners first in {q.win.sum()}, neither in {(~q.top & ~q.win).sum()}; places told wrong {q.top_off.sum()} and {q.win_off.sum()} | by season " + " ".join(f"{y} {int(x.top.sum())}-{int(x.win.sum())}" for y, x in q.groupby("s")) + " | by divisions " + " ".join(f"{y} {int(x.top.sum())}-{int(x.win.sum())}" for y, x in q.groupby("divs")) + f" -> {'DIVISION WINNERS FIRST' if ok else 'the overall table stays'}")


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[4] not in ("--trial", "--run"): sys.exit(__doc__)
    many = lambda a: pd.concat([pd.read_json(x, lines=True) for x in a.split(",")], ignore_index=True); d, t = many(sys.argv[2]), many(sys.argv[3]); t["L"] = t.S.where(t.now > 1, t["T"].max())
    if sys.argv[4] == "--trial": print(stamp(__file__)); trial(d, t); sys.exit()
    with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); tell(json.load(gzip.open(sys.argv[1], "rt")), d, t)
