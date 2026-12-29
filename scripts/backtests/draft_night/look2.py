"""J71, look 2: a quarterback's own slope in the night's price, what a price error costs the list, and the odds of still being there. PLAN.md, "Look 2", has the rules.
  python look2.py RAW DRAFTS.json FPECR.parquet      -> out/look2.txt"""
import json, os, subprocess, sys, tempfile
from multiprocessing import get_context

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); AV = os.path.join(HERE, "..", "draft_avail")
_t = tempfile.mkdtemp(); open(f"{_t}/players.json", "w").write("{}"); subprocess.run(["gcc", "-O3", "-shared", "-fPIC", "-o", f"{_t}/race.so", os.path.join(AV, "race.c"), "-lm"], check=True)
os.environ.update(RAW=_t, RACE_SO=f"{_t}/race.so"); sys.path[:0] = [HERE, AV]
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location("night", os.path.join(HERE, "lab.py")); N = importlib.util.module_from_spec(_s); _s.loader.exec_module(N); J = N.J65; say = N.say
import common as RC  # noqa: E402  (the race and its fit, as J33's odds were fitted)
POST = (5.63, .141); CLS = N.CLS; DRAWS = 20; C13 = list(range(2011, 2024))


def X4(f): q = (f.pos == "QB").astype(float); return np.column_stack([N.X(f, True), q * f.lp])
def fit4(rows): return np.linalg.lstsq(np.vstack([X4(f) for f, _ in rows]), np.concatenate([np.log(t) for _, t in rows]), rcond=None)[0]


def partA(R, FR, order, fmt):
    tgt = lambda y: (FR[y].loc[list(R[y][0])], np.array([R[y][0][i][0] for i in R[y][0]], float)); m3, m4, q3, q4 = [], [], [], []; moved = 0
    for y in CLS:
        f = FR[y]; b = fit4([tgt(z) for z in CLS if z != y]); order[y]["P4"] = N.place(pd.Series(X4(f) @ b, f.index)); top = [i for i, v in R[y][0].items() if v[0] <= N.TOP]; e = lambda k, q: float(np.mean([abs(order[y][k][i] - R[y][0][i][0]) for i in q]))
        qb = [i for i in top if f.pos[i] == "QB"]; m3.append(e("P3", top)); m4.append(e("P4", top)); q3.append(e("P3", qb)); q4.append(e("P4", qb)); moved += int((order[y]["P4"][top] != order[y]["P3"][top]).sum())
    assert moved, "P4 moves nobody"; g = np.array(m3) - m4; b = fit4([tgt(z) for z in CLS]); p0 = [float(np.mean([abs(order[y]["P0"][i] - v[0]) for i, v in R[y][0].items() if v[0] <= N.TOP])) for y in CLS]; g0 = np.array(p0) - m4
    say(f"\nA, {fmt}. P4 (P3 and a QB's own slope on his NFL pick): misses by {np.mean(m4):.2f} places, P3 {np.mean(m3):.2f}; closer by class " + ", ".join(f"{y} {v:+.2f}" for y, v in zip(CLS, g)) + f"; the QBs alone {np.mean(q4):.2f} against {np.mean(q3):.2f}")
    say("  all six: log slot = " + " ".join(f"{v:+.3f} {n}" for v, n in zip(b, ("", "log pick", "log experts", "QB", "RB", "TE", "QB x log pick")))); m, lo, hi = N.tr(g0); ok = g.mean() > 0 and (g > 0).sum() >= 4 and lo > 0 and (g0 > 0).sum() >= 5
    say(f"  against P0 {m:+.2f} [{lo:+.2f}, {hi:+.2f}], better in {(g0 > 0).sum()} of 6; RULE: {'P4' if ok else 'P3'} is the night's price, {fmt}"); return "P4" if ok else "P3", float(np.mean(m4 if ok else m3)), float(np.mean(p0))


def wrong(place, sd, r): return pd.Series(np.log(place) + sd * r.standard_normal(len(place))).rank(method="first").values
def spread_for(target, sizes):
    lo, hi = 0., 2.
    for _ in range(25):
        s = (lo + hi) / 2; r = np.random.default_rng(7); v = np.mean([np.abs(wrong(np.arange(1, n + 1), s, r) - np.arange(1, n + 1))[:N.TOP].mean() for n in sizes for _ in range(60)]); lo, hi = (s, hi) if v < target else (lo, s)
    return (lo + hi) / 2


_G = {}
def _one(a):
    k, c, sd = a; l, fmt, R, o, b, e, y = _G[(k, c)]; r = np.random.default_rng([c, ord(k), int(sd * 1e4)]); pl = np.arange(1, len(o) + 1); out = []
    for _ in range(DRAWS if sd else 1):
        q = wrong(pl, sd, r) if sd else pl.astype(float); n = 300 if sd else 1500; out.append([J.sim(-pl.astype(float), v, y, l["teams"], R, n=n) for v in (J.value(b, q, e), J.value(b, q, e, .5), -q)])
    return k, c, sd, np.mean(out, axis=0)


def partC(L, sds):
    for k, (l, fmt, R) in J.LEAGUES.items():
        O = L.orders(fmt); LO = {c: o for c, o in O.items() if c <= 2023}; y5 = L.worth(l, J.YEARS, range(2011, 2024)); y3 = L.worth(l, 3, C13); e = L.expected(y5, C13)
        for c in C13: _G[(k, c)] = (l, fmt, R, O[c], L.curve(y5, LO, c), e[O[c]].values, y3[O[c]].values)
    J.sim(np.array([-1., -2.]), np.array([2., 1.]), np.array([1., 1.]), 2, 1, n=1); jobs = [(k, c, s) for k in J.LEAGUES for c in C13 for s in [0.] + sds[J.LEAGUES[k][1]]]
    with get_context("fork").Pool(5) as p: res = p.map(_one, jobs, chunksize=4)
    say(f"\nC. What a wrong price costs: the room drafts by the real order, one seat by a price that misses by as much as ours; % over the room, classes 2011-2023, Years 1-3, {DRAWS} draws a class"); V = {}
    for (k, c, s, m) in res: V[(k, s, c)] = m
    for kind, ls in J.PAIRS.items():
        fmt = J.LEAGUES[ls[0]][1]
        for nm, s in zip(("the real price", "the night's price", "the stand-in"), [0.] + sds[fmt]):
            g = np.array([[np.mean([100 * (V[(k, s, c)][j][1] - V[(k, s, c)][j][0]) / np.mean([V[(k, s, z)][j][0] for z in C13]) for k in ls]) for c in C13] for j in range(3)]); d = g[1] - g[0]; i = np.random.default_rng(1).integers(0, 13, (20000, 13)); lo = np.percentile(d[i].mean(1), 1.25)
            say(f"  {kind}, {nm} (spread {s:.2f}): the list {g[0].mean():+.1f}%, up in {(g[0] > 0).sum()} of 13; that price alone {g[2].mean():+.1f}%; half and half {g[1].mean():+.1f}% ({d.mean():+.1f} on the list, low end {lo:+.1f}, up in {(d > 0).sum()} of 13)")
            if nm == "the night's price": say(f"    RULE, {kind}: {'the list is offered on the night' if g[0].mean() > 0 and (g[0] > 0).sum() >= 8 else 'the list waits for real prices'}; the weight {'goes to one half that night' if d.mean() > 0 and (d > 0).sum() >= 9 and lo > 0 else 'stays at three quarters'}")


def partD(L, DR, order, pick):
    B = {}
    for y in CLS:
        it = []; o = order[y][pick]; idx = list(o.index); x = o.values.astype(float); back = {i: n for n, i in enumerate(idx)}
        for n, q in enumerate(DR):
            if q["season"] != y or not q["sf"] or not N.usable(q): continue
            pk = np.zeros(len(idx), int); k = 0
            for no, pid, *_ in q["picks"]:
                i = L.ids.get((y, pid))
                if i is not None: pk[back[i]] = no; k += 1
            if k >= .75 * len(q["picks"]): it.append((n, max(p[0] for p in q["picks"]), x, x, pk, None))
        B[y] = RC.Bunch(it)
    ll = lambda b, a, s: (lambda r: r[0].sum() / r[1].sum())(b.run(2, a, s)); rows = []; PP, YY = [], []
    for y in CLS:
        a, s, _ = RC.fit([B[z] for z in CLS if z != y], 2, x0=(5.6, .2)); rows.append((ll(B[y], *POST), ll(B[y], a, s), a, s)); p = B[y].run(2, a, s, True)[2]; PP.append(p[0]); YY.append(p[1] == 1)
    d = [r[0] - r[1] for r in rows]; a, s, _ = RC.fit([B[z] for z in CLS], 2, x0=(5.6, .2)); say(f"\nD. Still there at a later pick, superflex, {sum(b.D for b in B.values())} real drafts begun within 3 days, odds off {pick}'s order: log loss with today's draft-day numbers (a {POST[0]}, s {POST[1]}) {np.mean([r[0] for r in rows]):.4f}, refitted {np.mean([r[1] for r in rows]):.4f}")
    say("  refitted is better by " + ", ".join(f"{y} {v:+.4f}" for y, v in zip(CLS, d)) + f"; all six: a {a:.2f}, s {s:.3f}"); say("  said / happened, held-out classes together: " + ", ".join(f"{100 * p:.0f}/{100 * h:.0f} ({100 * w:.0f}% of rows)" for _, w, p, h in RC.calib(np.concatenate(PP), np.concatenate(YY))))
    say(f"  RULE: {'the refitted numbers are the night' + chr(39) + 's' if sum(v > 0 for v in d) >= 5 else 'today' + chr(39) + 's draft-day numbers stay'}")


if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    N.selftest(); raw, dj, fp = sys.argv[1:]; say(N.stamp(__file__)); keep = N.out_[:]; L = J.Lab(raw, 2025); J.load_ids(L, raw); DR = json.load(open(dj))["drafts"]; E = N.experts(L, fp, raw)
    R, FR, order, _ = N.part1(L, DR, E, "sf", 3, True); R1, FR1, ord1, _ = N.part1(L, DR, E, "1qb", 200, False); N.out_[:] = keep; say("(the lines of look 1 above are rebuilt, not new)")
    p, e, e0 = partA(R, FR, order, "sf"); p1, f, f0 = partA(R1, FR1, ord1, "1qb"); N.part2(L, DR, order, p)
    n = [int((L.D.yr == y).sum()) for y in C13]; sds = {"sf": [spread_for(e, n), spread_for(e0, n)], "1qb": [spread_for(f, n), spread_for(f0, n)]}; partC(L, sds); partD(L, DR, order, p)
    open(os.path.join(HERE, "out", "look2.txt"), "w").write("\n".join(N.out_) + "\n")
