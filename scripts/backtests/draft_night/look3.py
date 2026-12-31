"""J71, look 3: how to draft on the night, when the price is only an estimate. PLAN.md, "Look 3", has the forms and the rules.
  python look3.py RAW DRAFTS.json FPECR.parquet      -> out/look3.txt"""
import ctypes, json, os, subprocess, sys
from multiprocessing import get_context

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import look2 as K
N, J, say, CLS, C13 = K.N, K.J, K.say, K.CLS, K.C13
HERE = os.path.dirname(os.path.abspath(__file__)); _so = f"{K._t}/sim3.so"; subprocess.run(["gcc", "-O3", "-shared", "-fPIC", "-o", _so, os.path.join(HERE, "sim3.c"), "-lm"], check=True)
_c = ctypes.CDLL(_so); _c.haul.restype = ctypes.c_double; D_ = ctypes.c_double; ROOM = (9.01, .077); DRAWS = 40
FORMS = {"3/4": (.75, 0), "1/2": (.5, 0), "3/4+room": (.75, 1), "1/2+room": (.5, 1)}


def haul(l, R, lp, e, y, b, w, slide, sp, n=300):
    P = min(len(lp), 95); a = lambda v: np.ascontiguousarray(np.asarray(v, float)[:P]).ctypes.data_as(ctypes.POINTER(D_))
    return _c.haul(P, l["teams"], R, n, D_(ROOM[0]), D_(ROOM[1]), int(slide), D_(sp), a(lp), a((1 - w) * np.log(np.maximum(e, 1))), a(y), a(b), D_(w))


def slid(lp, c, sp):
    """a man still there after c picks: the mean of a normal(his log price, sp) cut off below log(c + 1); as sim3.c"""
    from scipy.stats import norm
    if not c: return lp
    z = (np.log(c + 1) - lp) / sp; q = norm.sf(z); return np.where(q > 1e-9, lp + sp * norm.pdf(z) / np.maximum(q, 1e-300), np.log(c + 1) + sp / np.maximum(z, 1e-9))


_G = {}
def _one(a):
    k, c, sd = a; l, fmt, R, o, b, E, y = _G[(k, c)]; r = np.random.default_rng([c, ord(k), int(sd * 1e4)]); pl = np.arange(1, len(o) + 1); sp = (sd ** 2 + (ROOM[1] * np.pi / 3 ** .5) ** 2) ** .5; out = []
    for _ in range(DRAWS if sd else 1):
        lp = np.log(K.wrong(pl, sd, r) if sd else pl); n = 300 if sd else 3000
        out.append([haul(l, R, np.log(pl), E[0], y, b, 1., 0, sp, n)] + [haul(l, R, lp, e, y, b, w, s, sp, n) for e in E for w, s in FORMS.values()])
    return k, c, sd, np.mean(out, axis=0)


def slot_odds(L, classes=None):
    """F1's check (draft_list/lab.py --checks): our odds swapped for what the NFL pick alone says, same buckets"""
    classes = classes or C13; D = L.D; t = L.tier(); P = L.P.copy(); lp = (np.log(D.pick.values) - 4.5)[:, None]
    for p in J.POS:
        for c in classes:
            tr, te = ((D.pos == p) & (D.yr != c) & (D.yr <= classes[-1])).values, ((D.pos == p) & (D.yr == c)).values; q = np.maximum.accumulate(np.array([LogisticRegression(C=1).fit(lp[tr], (t[tr] <= i) * 1).predict_proba(lp[te])[:, 1] for i in (0, 1, 2)])); P[te] = np.column_stack([q[0], q[1] - q[0], q[2] - q[1], 1 - q[2]])
    return P


def sims(L, sds):
    P1 = slot_odds(L); P0 = L.P
    for k, (l, fmt, R) in J.LEAGUES.items():
        O = L.orders(fmt); LO = {c: o for c, o in O.items() if c <= 2023}; y5 = L.worth(l, J.YEARS, range(2011, 2024)); y3 = L.worth(l, 3, C13); L.P = P0; e = L.expected(y5, C13); L.P = P1; s = L.expected(y5, C13); L.P = P0
        for c in C13: _G[(k, c)] = (l, fmt, R, O[c], L.curve(y5, LO, c), (e[O[c]].values, s[O[c]].values), y3[O[c]].values)
    a = _G[("A", 2020)]; pl = np.arange(1, len(a[3]) + 1); m, v = J.sim(-pl.astype(float), J.value(a[4], pl, a[5][0]), a[6], 12, a[2], n=300); h = haul(a[0], a[2], np.log(pl), a[5][0], a[6], a[4], .75, 0, .3); assert abs(h - v) < 1e-3 * v, (h, v)      # the same drafts as J65's simulator when nothing slides
    assert abs(haul(a[0], a[2], np.log(pl), a[5][0], a[6], a[4], .75, 1, .3) - h) > 1e-6, "the slide moves nothing"
    with get_context("fork").Pool(4) as p: res = p.map(_one, [(k, c, s) for k in J.LEAGUES for c in C13 for s in (0., sds[J.LEAGUES[k][1]])], chunksize=4)
    V = {(k, s > 0, c): m for k, c, s, m in res}; F_ = list(FORMS); pick = {}
    say(f"\nThe night in thirteen classes (2011-2023, Years 1-3): the room drafts by the real order, our seat by a price wrong by {sds['sf']:.2f} (superflex) / {sds['1qb']:.2f} (one QB) in log places; {DRAWS} draws a class; % over the room")
    for kind, ls in J.PAIRS.items():
        base = {k: {n: np.mean([V[(k, n, z)][0] for z in C13]) for n in (True, False)} for k in ls}; g = lambda j, n: np.array([np.mean([100 * (V[(k, n, c)][1 + j] - V[(k, n, c)][0]) / base[k][n] for k in ls]) for c in C13])
        for n in (True, False):
            say(f"  {kind}, {'the price is an estimate' if n else 'the real price (reported)'}"); win = {}
            for j, f in enumerate(F_):
                v, s = g(j, n), g(j + 4, n); d, ds = v - g(0, n), s - g(4, n); i = np.random.default_rng(1).integers(0, 13, (20000, 13)); lo = np.percentile(d[i].mean(1), 100 * .05 / 3); ok = j and d.mean() > 0 and (d > 0).sum() >= 9 and lo > 0 and v.mean() > 0 and (v > 0).sum() >= 8 and ds.mean() > 0
                say(f"    {f:9s} {v.mean():+.1f}%, up in {(v > 0).sum()} of 13" + (f"; on 3/4 {d.mean():+.1f}, low end {lo:+.1f}, up in {(d > 0).sum()}" if j else "") + f"; with his NFL pick in place of our odds {s.mean():+.1f}%" + (f" ({ds.mean():+.1f} on 3/4)" if j else "") + (f"; {'PASSES' if ok else 'fails'}" if j and n else ""))
                if ok and n: win[f] = v.mean()
            if n:
                best = max(win, key=win.get) if win else None
                if best and "1/2" in win and win[best] - win["1/2"] < 1: best = "1/2"
                pick[kind] = best; say(f"    RULE, {kind}: {best or 'no form passes; the list waits for real prices'}")
    return pick


def replays(L, DR, order, key, sd):
    """real superflex drafts of 2021-2023 begun within 3 days: our seat by each form on the night's price, everyone else makes the picks they made"""
    D = L.D; l = J.LEAGUES["A"][0]; O = {c: o for c, o in L.orders("sf").items() if c <= 2023}; y5 = L.worth(l, 5, range(2011, 2024)); y3 = L.worth(l, 3, [2021, 2022, 2023]); e = L.expected(y5, [2021, 2022, 2023]); sp = (sd ** 2 + (ROOM[1] * np.pi / 3 ** .5) ** 2) ** .5; T_ = {f: {y: [] for y in (2021, 2022, 2023)} for f in ["own", "price"] + list(FORMS)}; tab = {}
    for y in (2021, 2022, 2023):
        o = np.array(order[y][key].sort_values().index); b = L.curve(y5, O, y); lp = np.log(np.arange(1, len(o) + 1)); le = np.log(np.maximum(e[o].values, 1)); w3 = y3[o].values; at = {i: n for n, i in enumerate(o)}
        for f, (w, s) in list(FORMS.items()) + [("price", (1., 0))]: tab[(y, f)] = np.array([w * np.log(J.F(b, np.exp(slid(lp, c, sp) if s else lp))) + (1 - w) * le for c in range(90)])
        for q in DR:
            if q["season"] != y or not q["sf"] or not N.usable(q): continue
            got = {p[0]: L.ids.get((y, p[1])) for p in q["picks"]}; got = {n: at[i] for n, i in got.items() if i is not None}
            if len(got) < 12 or len(got) < .75 * len(q["picks"]): continue
            M, t = max(p[0] for p in q["picks"]), q["teams"]; T_["own"][y].append(sum(w3[i] for i in got.values()) / t)
            for f in ["price"] + list(FORMS):
                x = 0.
                for seat in range(t):
                    g = np.zeros(len(o), bool)
                    for n in range(1, M + 1):
                        r = got.get(n)
                        if r is None: continue
                        if (n - 1) % t == seat: u = int(np.argmax(np.where(g, -1e9, tab[(y, f)][min(n - 1, 89)]))); x += w3[u]; g[u] = True
                        else: g[r if not g[r] else int(np.argmin(g))] = True
                T_[f][y].append(x / t)
    say(f"\nReal superflex drafts of 2021-2023 begun within 3 days, on the night's price ({key}), against the managers' own picks (three classes, reported)")
    for f in ["price"] + list(FORMS): a, m = sum(T_[f].values(), []), sum(T_["own"].values(), []); say(f"  {'that price alone' if f == 'price' else f:16s} {100 * (np.mean(a) / np.mean(m) - 1):+.1f}%; " + ", ".join(f"{y} {100 * (np.mean(T_[f][y]) / np.mean(T_['own'][y]) - 1):+.0f}%" for y in T_[f]) + f"; the classes weighed alike {np.mean([100 * (np.mean(T_[f][y]) / np.mean(T_['own'][y]) - 1) for y in T_[f]]):+.1f}%")


if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    N.selftest(); assert np.allclose(slid(np.log([30., 40.]), 5, .3), np.log([30., 40.]), atol=1e-6) and slid(np.log([3.]), 11, .3)[0] > np.log(12); raw, dj, fp = sys.argv[1:]; say(N.stamp(__file__)); keep = N.out_[:]; L = J.Lab(raw, 2025); J.load_ids(L, raw); DR = json.load(open(dj))["drafts"]; E = N.experts(L, fp, raw)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        R, FR, order, _ = N.part1(L, DR, E, "sf", 3, True); R1, FR1, ord1, _ = N.part1(L, DR, E, "1qb", 200, False); p, e, _ = K.partA(R, FR, order, "sf"); p1, f, _ = K.partA(R1, FR1, ord1, "1qb")
    N.out_[:] = keep; n = [int((L.D.yr == y).sum()) for y in C13]; sds = {"sf": K.spread_for(e, n), "1qb": K.spread_for(f, n)}; sims(L, sds); replays(L, DR, order, p, sds["sf"])
    open(os.path.join(HERE, "out", "look3.txt"), "w").write("\n".join(N.out_) + "\n")
