"""J72. The draft list again, on real prices. PLAN.md has the forms and the rules.
  python relist.py RAW DRAFTS.json FPECR.parquet      -> out/run.txt, out/run.json
RAW, DRAFTS, FPECR: as ../draft_night/lab.py. orders.csv: prices.py."""
import contextlib, ctypes, io, json, os, subprocess, sys, tempfile, time
for _v in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_v, '1')      # four processes, one thread each
from multiprocessing import get_context

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "draft_night"), os.path.dirname(HERE)]
import look3 as M  # noqa: E402  (J71: the slide, the slot odds, the night's price; through it J65's lab)
from stamp import stamp  # noqa: E402
N, J, K2 = M.N, M.J, M.K; from mended import FULLBACKS; POS = J.POS; C13 = list(range(2011, 2024)); out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
_so = os.path.join(tempfile.mkdtemp(), "sim4.so"); subprocess.run(["gcc", "-O3", "-shared", "-fPIC", "-o", _so, os.path.join(HERE, "sim4.c"), "-lm"], check=True)
_c = ctypes.CDLL(_so); _c.haul.restype = ctypes.c_double; _c.choose.restype = ctypes.c_int; D_ = ctypes.c_double; PD, PI = ctypes.POINTER(D_), ctypes.POINTER(ctypes.c_int)
arr = lambda v, P: np.ascontiguousarray(np.asarray(v, float)[:P]).ctypes.data_as(PD)
A_, S_, CAND = 9.01, .077, 12                       # N214's race; men looked at a pick
GRID = (.3, 1., 3., 10., 30., 100., 1000.); LOOKS = 4; NSIM = 400


def haul(l, R, V, y, ahead=0, n=NSIM):
    P = min(len(V), 95); return _c.haul(P, l["teams"], R, n, D_(A_), D_(S_), ahead, CAND, arr(np.log(np.arange(1, len(V) + 1) + A_), P), arr(V, P), arr(y, P))


def orders(lab, fmt):
    """J65's orders for 2019-2023 (and 2024 for the lock), the real ones of prices.py for 2011-2018"""
    O = dict(J.Lab.orders(lab, fmt)); m = pd.read_csv(os.path.join(HERE, "orders.csv")); m = m[m.fmt == fmt]; at = {(y, p, k): i for i, y, p, k in zip(lab.D.index, lab.D.yr, lab.D.pos, lab.D.pick)}
    for y, d in m.groupby("yr"): d = d.sort_values("place"); got = [at.get((y, p, k)) for p, k in zip(d.pos, d.pick)]; O[int(y)] = [i for i in got if i is not None]; fb = sum(z == y for _, z in FULLBACKS); assert got.count(None) in (0, fb) and len(O[int(y)]) == (lab.D.yr == y).sum(), (y, got.count(None), fb)      # (Dec 31) the fullbacks are in the price file and, since J109, out of the odds: nobody else may be missing
    return O


# ---- a Poisson fit with a ridge on some columns; y in units of its own mean, so one grid of strengths serves every league
def ridge(X, y, off, pen, lam):
    b = np.zeros(X.shape[1]); Pn = np.diag(np.asarray(pen, float) * lam)
    for _ in range(40):
        mu = np.exp(np.clip(off + X @ b, -12, 12)); H = X.T @ (X * mu[:, None]) + Pn + 1e-8 * np.eye(len(b)); st = np.linalg.solve(H, X.T @ (y - mu) - Pn @ b); m = np.abs(st).max(); b = b + st * min(1, 2 / max(m, 1e-9))
        if m < 1e-7: break
    return b
def dev(y, mu): mu = np.maximum(mu, 1e-9); return float(2 * np.sum(np.where(y > 0, y * np.log(np.maximum(y, 1e-12) / mu), 0) - (y - mu)))


class League:
    """everything one league needs, learned with class c left out (and class z too, for picking a ridge)"""
    def __init__(self, lab, k, odds, upto=2023):
        self.l, self.fmt, self.R = J.LEAGUES[k]; D = self.D = lab.D; self.lab = lab; self.O = {c: o for c, o in lab.orders(self.fmt).items() if c <= upto + 1}; self.y5 = lab.worth(self.l, J.YEARS, range(2011, upto + 1)); self.y = self.y5.values; self.tier = lab.tier(); self.odds = odds
        self.yr, self.ps, self.pick = D.yr.values, D.pos.values, D.pick.values.astype(float); self.T = {p: self.ps == p for p in POS}; self._m = {}
        self.place = np.full(len(D), np.nan)
        for c, o in self.O.items(): self.place[o] = np.arange(1, len(o) + 1)
    def ours(self, skip):
        """expected worth from the odds, the outcome worths from every class not in skip"""
        if skip in self._m: return self._m[skip]
        e = np.full(len(self.D), np.nan); ok0 = ~np.isnan(self.y) & ~np.isin(self.yr, skip)
        for p in POS:
            ok = ok0 & self.T[p]; m = [self.y[ok & (self.tier == i)].mean() if (ok & (self.tier == i)).any() else np.nan for i in range(4)]
            for i in (0, 1, 2):
                if np.isnan(m[i]): m[i] = m[i + 1] if i and not np.isnan(m[i + 1]) else np.nanmax(m)
            e[self.T[p]] = self.odds[self.T[p]] @ np.array(m)
        self._m[skip] = np.maximum(e, 1.); return self._m[skip]
    def rows(self, skip): return ~np.isnan(self.y) & ~np.isin(self.yr, skip) & (self.place <= J.CURVE_SLOTS) & (self.yr <= 2023)
    def curve(self, skip): return self.lab.curve(self.y5, {z: o for z, o in self.O.items() if z not in skip and z <= 2023})
    def slot(self, skip):
        """what the NFL pick alone says a man is worth, by position"""
        v = np.ones(len(self.D)); w = ~np.isnan(self.y) & ~np.isin(self.yr, skip); u = self.y[w].mean()
        for p in POS: q = w & self.T[p]; X = np.column_stack([np.ones(len(self.D)), np.log(self.pick) - 4]); v[self.T[p]] = u * np.exp((X @ ridge(X[q], self.y[q] / u, np.zeros(q.sum()), (0, 0), 0))[self.T[p]])
        return np.maximum(v, 1.)
    def XP(self):
        s = np.where(np.isnan(self.place), 99, self.place); ls = np.log(s) - 3; return np.column_stack([np.ones(len(s)), ls, s / 30] + [self.T[p] * 1. for p in POS] + [self.T[p] * ls for p in POS]), (0, 0, 0) + (1,) * 8
    def XS(self, F, e, sl): return np.column_stack([np.ones(len(F)), np.log(F) - 5, np.log(e) - 5, np.log(sl) - 5] + [self.T[p] * 1. for p in POS]), (0,) + (1,) * 7
    def parts(self, c, form, w=.75, lam=None):
        """value of every man for class c by a form; the ridge picked inside the other classes"""
        skip = (c,); b = self.curve(skip); F = J.F(b, np.where(np.isnan(self.place), 99, self.place)); e = self.ours(skip)
        if form == "now": return F ** w * e ** (1 - w), None
        tr = [z for z in C13 if z != c and self.rows(()).dot(self.yr == z) > 0]
        def design(sk):
            if form == "P": X, pen = self.XP(); return X, pen, np.zeros(len(X))
            f, g = J.F(self.curve(sk), np.where(np.isnan(self.place), 99, self.place)), self.ours(sk); X, pen = self.XS(f, g, self.slot(sk)); return X, pen, np.log(f ** .75 * g ** .25)
        if lam is None:
            loss = np.zeros(len(GRID))
            for z in tr:
                X, pen, off = design((c, z)); q, h = self.rows((c, z)), self.rows((c,)) & (self.yr == z); u = self.y[q].mean(); o2 = off - (np.log(u) if form == "S" else 0)
                for i, g in enumerate(GRID): loss[i] += dev(self.y[h] / u, np.exp(np.clip(o2[h] + X[h] @ ridge(X[q], self.y[q] / u, o2[q], pen, g), -12, 12)))
            lam = GRID[int(np.argmin(loss))]
        X, pen, off = design(skip); q = self.rows(skip); u = self.y[q].mean(); o2 = off - (np.log(u) if form == "S" else 0); v = np.maximum(u * np.exp(np.clip(o2 + X @ ridge(X[q], self.y[q] / u, o2[q], pen, lam), -12, 12)), 1.)
        return (v ** w * e ** (1 - w) if form == "P" else v), lam


FORMS = {"now": ("now", .75, 0), "H": ("now", .5, 0), "P": ("P", .75, 0), "S": ("S", .75, 0), "A": ("now", .75, 1)}
_L = {}
def _job(a):
    """one league, one class: the market's haul and each form's, Years 1-3 and (2011-2021) Years 1-5"""
    k, c, od = a; G, y3, y5 = _L[(k, od)]; o = G.O[c]; m = -np.arange(1., len(o) + 1); V, lam = {}, {}
    for f, (form, w, ah) in FORMS.items():
        if (form, w) not in V: V[(form, w)], lam[f] = G.parts(c, form, w)
    r = {f: [haul(G.l, G.R, V[(form, w)][o], y[o], ah) if y is not None else np.nan for y in (y3, y5 if c <= 2021 else None)] for f, (form, w, ah) in FORMS.items()}; r["market"] = [haul(G.l, G.R, m, y[o]) if y is not None else np.nan for y in (y3, y5 if c <= 2021 else None)]
    for w in (.25, .5): r[f"w{w}"] = [haul(G.l, G.R, G.parts(c, "now", w)[0][o], y3[o]), np.nan]
    for x in ("P", "S"): r[x + "A"] = [haul(G.l, G.R, V[FORMS[x][:2]][o], y3[o], 1), np.nan]
    now = np.argsort(-V[("now", .75)][o], kind="stable")[:36]; mv = {f: int((np.argsort(-V[(form, w)][o], kind="stable")[:36] != now).sum()) for f, (form, w, ah) in FORMS.items()}
    return k, c, od, r, lam, mv, {f: [int(o[i]) for i in np.argsort(-V[FORMS[f][:2]][o], kind="stable")[:60]] for f in ("now", "H", "P", "S")}


def boot(d, a): d = np.asarray(d, float); i = np.random.default_rng(1).integers(0, len(d), (20000, len(d))); return float(np.percentile(d[i].mean(1), a))


def grade(res, h=0):
    """% of the market's usual haul, league by league, then the two leagues of a kind averaged"""
    B = {(k, od): np.nanmean([r["market"][h] for (kk, c, oo), r in res.items() if kk == k and oo == od]) for k, od in {(k, od) for k, _, od in res}}; cls = [c for c in C13 if h == 0 or c <= 2021]
    return {(kind, od, f): np.array([np.mean([100 * (res[(k, c, od)][f][h] - res[(k, c, od)]["market"][h]) / B[(k, od)] for k in ls]) for c in cls]) for kind, ls in J.PAIRS.items() for od in (0, 1) for f in next(iter(res.values())) if f != "market"}


def step12(L, slotP):
    P0 = L.P; tasks = []
    for k in J.LEAGUES:
        for od, P in ((0, P0), (1, slotP)): G = League(L, k, P); _L[(k, od)] = (G, L.worth(G.l, 3, C13).values, L.worth(G.l, 5, range(2011, 2022)).values); tasks += [(k, c, od) for c in C13]
    G = _L[("A", 0)][0]; v0 = G.parts(2016, "now")[0]; vs = G.parts(2016, "S", lam=1e9)[0]; q = G.O[2016]; assert (np.argsort(-v0[q], kind="stable") == np.argsort(-vs[q], kind="stable")).all(), "the strongest ridge isn't today's list"
    with get_context("fork").Pool(4) as p: got = p.map(_job, tasks, chunksize=2)
    res = {(k, c, od): r for k, c, od, r, *_ in got}; mv = {f: sum(m[f] for *_, od, _r, _l, m, _o in got if od == 0) for f in FORMS}; assert all(mv[f] > 0 for f in ("H", "P", "S")), mv; G3, G5 = grade(res), grade(res, 1)
    ah = sum(abs(r["A"][0] - r["now"][0]) > 1e-9 for (k, c, od), r in res.items() if od == 0); assert ah > 0, "looking ahead changes nothing"
    for f in ("P", "S"): say(f"  {f}'s ridge, by class and league: " + ", ".join(f"{g:g} x{n}" for g, n in pd.Series([l[f] for *_, od, _r, l, _m, _o in got if od == 0]).value_counts().sort_index().items()))
    win, chal = {}, {}
    for kind in J.PAIRS:
        g = lambda f, od=0: G3[(kind, od, f)]
        say(f"\n{kind}: % over drafting by the real price, Years 1-3, classes 2011-2023 (13)"); say("  Step 1, today's formula by the market's weight: " + "; ".join(f"{n} {g(f).mean():+.1f} [{boot(g(f), 5):+.1f}, {boot(g(f), 95):+.1f}], ahead in {(g(f) > 0).sum()}, 2021-23 {g(f)[-3:].mean():+.1f}, with his NFL pick for our odds {g(f, 1).mean():+.1f}" for n, f in (("1/4", "w0.25"), ("1/2", "w0.5"), ("3/4 (today)", "now"))))
        say("  Step 2, over today's list")
        ok, near = {}, {}
        for f in ("H", "P", "S", "A"):
            d = g(f) - g("now"); lo = boot(d, 5 / LOOKS); p = d.mean() > 0 and (d > 0).sum() >= 9 and lo > 0 and d[-3:].mean() >= 0; d5 = G5[(kind, 0, f)] - G5[(kind, 0, "now")]; ds = g(f, 1) - g("now", 1)
            say(f"    {f}: {d.mean():+.1f} (so {g(f).mean():+.1f} over the price), low end {lo:+.1f}, ahead in {(d > 0).sum()}, 2021-23 {d[-3:].mean():+.1f}; Years 1-5 {d5.mean():+.1f}, ahead in {(d5 > 0).sum()} of 11; with his NFL pick for our odds {ds.mean():+.1f}; {'PASSES' if p else 'fails'}"); say("       " + " ".join(f"{str(c)[2:]}:{x:+.0f}" for c, x in zip(C13, d)))
            if p: ok[f] = d.mean()
            if (d > 0).sum() >= 8 and d.mean() >= 1: near[f] = d.mean()
        for f in ("PA", "SA"): d = g(f) - g("now"); say(f"    {f} (with a look ahead, reported): {d.mean():+.1f}, ahead in {(d > 0).sum()}")
        win[kind] = max(ok, key=ok.get) if ok else None; chal[kind] = None if ok else max(near, key=near.get) if near else None
        say(f"  RULE, {kind}: " + (f"{win[kind]} passes" if ok else f"nothing passes; January's challenger: {chal[kind] or 'none'}"))
    return {(k, c): o for k, c, od, _r, _l, _m, o in got if od == 0}, win, chal, {f"{a}|{b}|{c}": [round(float(x), 2) for x in v] for (a, b, c), v in G3.items()}


def replays(L, DR, lists):
    """real drafts of 2021-2023: our seat straight down each list, everyone else makes the picks they made"""
    say("\nReal drafts of 2021-2023, our seat straight down each list (League A's worths for superflex, C's for one QB), Years 1-3, against the managers' own picks and today's list")
    for kind, k, sf in (("superflex", "A", True), ("one QB", "C", False)):
        y3 = L.worth(J.LEAGUES[k][0], 3, [2021, 2022, 2023]).values
        for n, a, b in (("begun within 3 days", -.5, 3), ("5 to 21 days after", 5, 21)):
            T_ = {f: {c: [] for c in (2021, 2022, 2023)} for f in ("own", "now", "H", "P", "S")}
            for q in DR:
                c = q["season"]
                if c not in (2021, 2022, 2023) or bool(q["sf"]) != sf or not N.usable(q, 200) or not a <= q["day"] <= b: continue
                got = {p[0]: L.ids.get((c, p[1])) for p in q["picks"]}; got = {m: i for m, i in got.items() if i is not None}
                if len(got) < 12 or len(got) < .75 * len(q["picks"]): continue
                o = _L[(k, 0)][0].O[c]; last, t = max(p[0] for p in q["picks"]), q["teams"]; T_["own"][c].append(sum(y3[i] for i in got.values()) / t)
                for f in ("now", "H", "P", "S"):
                    lst = lists[(k, c)][f] + [i for i in o if i not in set(lists[(k, c)][f])]; x = 0.
                    for seat in range(t):
                        gone = set()
                        for m in range(1, last + 1):
                            r = got.get(m)
                            if r is None: continue
                            if (m - 1) % t == seat: u = next(i for i in lst if i not in gone); gone.add(u); x += y3[u]
                            else: gone.add(r if r not in gone else next(i for i in o if i not in gone))
                    T_[f][c].append(x / t)
            m = {f: {c: np.mean(v) for c, v in z.items() if v} for f, z in T_.items()}; say(f"  {kind}, {n} ({', '.join(str(len(v)) for v in T_['own'].values())} drafts): " + "; ".join(f"{f} {np.mean([100 * (m[f][c] / m['own'][c] - 1) for c in m['own']]):+.1f}% ({'/'.join(f'{100 * (m[f][c] / m[chr(111) + chr(119) + chr(110)][c] - 1):+.0f}' for c in m['own'])})" for f in ("now", "H", "P", "S")))


def tes(L):
    say("\nTEs in the first 24 of League A's list by tight end premium (classes 2011-2023, average)")
    keep = J.LEAGUES["A"]
    for te in (0., .5, 1.):
        J.LEAGUES["A"] = (dict(keep[0], tep=te),) + keep[1:]; G = League(L, "A", L.P); r = {f: np.mean([(G.ps[np.array(G.O[c])[np.argsort(-G.parts(c, FORMS[f][0], FORMS[f][1], 10.)[0][G.O[c]], kind="stable")[:24]]] == "TE").sum() for c in C13]) for f in ("now", "H", "P", "S")}; say(f"  +{te:g}: " + ", ".join(f"{f} {v:.1f}" for f, v in r.items()))
    J.LEAGUES["A"] = keep


# ---- step 3: the evening, our seat on the estimate itself
def night(L, order, ord1, k4):
    from scipy.stats import norm  # noqa: F401
    say("\nStep 3. The evening: the room by the real order, our seat by the estimate (2021-2023: NFL pick, experts, position; 2011-2020: NFL pick and position, each from the other classes)"); D = L.D; use, E = {}, {}
    for fmt, od4 in (("sf", order), ("1qb", ord1)):
        O = L.orders(fmt); X = lambda i: np.column_stack([np.ones(len(i)), np.log(D.pick[i].astype(float)), *[(D.pos[i] == p) * 1. for p in ("QB", "RB", "TE")], (D.pos[i] == "QB") * np.log(D.pick[i].astype(float))])
        for c in C13:
            if c >= 2021: s = od4[c][k4[fmt]].sort_values(); E[(fmt, c)] = list(s.index)
            else: z = [y for y in C13 if y != c]; b = np.linalg.lstsq(np.vstack([X(O[y][:60]) for y in z]), np.concatenate([np.log(np.arange(1, len(O[y][:60]) + 1)) for y in z]), rcond=None)[0]; E[(fmt, c)] = [i for _, i in sorted(zip(X(O[c]) @ b, O[c]))]
        at = {c: {i: s + 1 for s, i in enumerate(E[(fmt, c)])} for c in C13}; er = {c: np.array([np.log(at[c][i] / (s + 1)) for s, i in enumerate(O[c][:36])]) for c in C13}; E[(fmt, "sd")] = {c: float(np.sqrt(np.mean(np.concatenate([er[y] for y in C13 if y != c]) ** 2))) for c in C13}
        say(f"  {fmt}: places missed over the first 36: " + ", ".join(f"{c} {np.mean([abs(at[c][i] - s - 1) for s, i in enumerate(O[c][:36])]):.1f}" for c in C13))
    F_ = {"3/4": (.75, 0), "1/2": (.5, 0), "1/2+slide": (.5, 1)}
    for kind, ls in J.PAIRS.items():
        r = {f: np.zeros(13) for f in list(F_) + ["the estimate alone"]}
        for k in ls:
            G, y3, _ = _L[(k, 0)]; H, B = {f: [] for f in r}, []
            for c in C13:
                o = G.O[c]; at = {i: s + 1 for s, i in enumerate(E[(G.fmt, c)])}; lp = np.log([at[i] for i in o]); b, e = G.curve((c,)), G.ours((c,))[o]; sp = (E[(G.fmt, "sd")][c] ** 2 + (S_ * np.pi / 3 ** .5) ** 2) ** .5
                B.append(M.haul(G.l, G.R, np.log(np.arange(1, len(o) + 1)), e, y3[o], b, 1., 0, sp, 2000)); [H[f].append(M.haul(G.l, G.R, lp, e, y3[o], b, w, s, sp, 2000)) for f, (w, s) in {**F_, "the estimate alone": (1., 0)}.items()]
            for f in r: r[f] += 100 * (np.array(H[f]) - np.array(B)) / np.mean(B) / 2
        say(f"  {kind}, % over a seat that knows the real order")
        for f in r: say(f"    {f:18s} {r[f].mean():+.1f} [{boot(r[f], 5):+.1f}, {boot(r[f], 95):+.1f}], ahead in {(r[f] > 0).sum()} of 13, 2021-23 {r[f][-3:].mean():+.1f}   " + " ".join(f"{str(c)[2:]}:{x:+.0f}" for c, x in zip(C13, r[f])))
        d, d2 = r["1/2"] - r["3/4"], r["1/2+slide"] - r["1/2"]; a, s = d.mean() > 0, d2.mean() > 0 and (d2 > 0).sum() >= 9 and boot(d2, 5) > 0; say(f"    1/2 over 3/4 {d.mean():+.1f}, low end (5%) {boot(d, 5):+.1f}, ahead in {(d > 0).sum()}; the slide on top {d2.mean():+.1f}, low end {boot(d2, 5):+.1f}, ahead in {(d2 > 0).sum()}"); use[kind] = ("1/2" + ("+slide" if s else "")) if a else "3/4"; say(f"  RULE, {kind}: {use[kind]} that evening")
    return use


def selftest(L):
    G = J.gains(L, 3, C13); got = {k: round(float(np.mean([v[0] for v in G[k].values()])), 1) for k in G}; assert got == dict(A=8.2, B=8.3, C=11.1, D=16.3), got
    V = np.array([100., 99., 50., 40.]); mu = np.log(np.array([1., 30., 3., 4.]) + A_); g = (ctypes.c_char * 4)(*[b"\0"] * 4); o = (ctypes.c_int * 4)(0, 1, 2, 3); f = lambda k, g=g: _c.choose(4, g, 0, k, CAND, D_(S_), arr(mu, 4), arr(V, 4), o)
    assert f(-1) == 0 and f(3) == 0; W = np.array([99., 100., 50., 40.]); o2 = (ctypes.c_int * 4)(1, 0, 2, 3); assert _c.choose(4, g, 0, 1, CAND, D_(S_), arr(mu, 4), arr(W, 4), o2) == 0, "the man who'll last isn't waited for"
    assert _c.choose(4, g, 0, -1, CAND, D_(S_), arr(mu, 4), arr(W, 4), o2) == 1; assert _c.choose(4, (ctypes.c_char * 4)(*[b"\1"] * 4), 4, 1, CAND, D_(S_), arr(mu, 4), arr(W, 4), o2) == -1, "everyone gone"
    return got


def main(raw, dj, fp):
    t0 = time.time(); tick = lambda w: print(f'  .. {w} {time.time() - t0:.0f} s', file=sys.stderr, flush=True)
    say(stamp(__file__)); L = J.Lab(raw, 2025); J.load_ids(L, raw); say(f"J65 rebuilt on its old orders first: {selftest(L)}"); DR = json.load(open(dj))["drafts"]
    with contextlib.redirect_stdout(io.StringIO()):
        E = N.experts(L, fp, raw); R, FR, order, _ = N.part1(L, DR, E, "sf", 3, True); R1, FR1, ord1, _ = N.part1(L, DR, E, "1qb", 200, False); p, _, _ = K2.partA(R, FR, order, "sf"); p1, _, _ = K2.partA(R1, FR1, ord1, "1qb")
    tick('prices'); L.orders = lambda fmt: orders(L, fmt); slotP = M.slot_odds(L)
    lists, win, chal, G = step12(L, slotP); tick('steps 1 and 2'); replays(L, DR, lists); tick('real drafts'); tes(L); tick('TEs'); use = night(L, order, ord1, {"sf": p, "1qb": p1})
    json.dump(dict(win=win, challenger=chal, night=use, by_class=G), open(os.path.join(HERE, "out", "run.json"), "w"), indent=1); open(os.path.join(HERE, "out", "run.txt"), "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
