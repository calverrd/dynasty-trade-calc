"""Weekly Report cuts and tags (PLAN.md, filed with this file). python3 -W ignore lab.py REPO DP_GIT_CLONE [--dry]   (--dry shuffles every outcome)"""
import datetime as dt, inspect, math, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
ROOT, DP = sys.argv[1:3]; DRY = "--dry" in sys.argv; rng = np.random.default_rng(1222)
sys.path[:0] = [os.path.join(ROOT, "scripts/report"), os.path.join(ROOT, "scripts/backtests/scout_trade_values")]
import build_report as br, t4_helpers as H
H.DP = DP; FIRST, SCORE, LAST, WK = 2013, 2016, 2025, range(5, 14); mean = lambda v: float(np.mean(v)) if len(v) else np.nan
SRC = inspect.getsource(br.movers); P1, P2 = 'now = [r for r in rows if W - 3 <= r["w"]][-3:]', 'if max(a["score"], b["score"]) < 35: continue'
assert SRC.count(P1) == 1 and SRC.count(P2) == 1
def movers_fn(n):
    g = dict(vars(br)); exec(SRC.replace(P1, f'now = [r for r in rows if W - {n} <= r["w"]][-{n}:]').replace(P2, 'if max(a["score"], b["score"]) < 25: continue'), g); return g["movers"]
MF = {n: movers_fn(n) for n in (2, 3, 4)}
def nxt(rows, W, span, k):
    f = [r["fp"] for r in rows if W < r["w"] <= W + span][:k]; return mean(f) if len(f) >= 2 else np.nan

M, S, prev = [], [], {}
for y in range(FIRST - 1, LAST + 1):
    d, P = br.load_stats(ROOT, y); SK = [p for p in P.values() if p["pos"] in ("RB", "WR", "TE")]
    for i, p in P.items(): p["id"] = i
    if y >= FIRST:
        tc = br.team_carries(P); tw = {}; by = {}
        for p in SK:
            by.setdefault((p["n"], p["pos"]), []).append(p)
            for r in p["rows"]: tw.setdefault(r["tm"], set()).add(r["w"])
        for W in WK:
            for n, f in MF.items():
                for m in f(SK, W, tc):
                    c = [p for p in by[(m["n"], m["pos"])] if any(r["w"] <= W and r["tm"] == m["tm"] for r in p["rows"])]
                    if len(c) != 1: continue
                    p = c[0]; g = [r for r in p["rows"] if r["w"] <= W]; now = g[-m["g_now"]:]; be = g[:len(g) - m["g_now"]]; ea = now[:-1]
                    off = {}
                    if m["d"] > 0:   # newest_game()'s rule at three cuts: snaps or that game's role score under his other window games
                        sn = mean([r["snpp"] for r in ea]) - now[-1]["snpp"]; rl = mean([br.role(p["pos"], [r], tc)["score"] for r in ea]) - br.role(p["pos"], [now[-1]], tc)["score"]
                        off = {f"off{q}": sn >= q or rl >= q for q in (10, 15, 20)}
                        assert off["off15"] == bool((m["late"] or {}).get("off")), (y, W, m["n"])
                    M.append(dict(y=y, W=W, n=n, id=p["id"], nm=m["n"], pos=m["pos"], d=m["d"], hi=max(m["now"], m["was"]), exp=m["exp"], xb=m["xfp_was"], xn=m["xfp_now"], fb=m["fp_was"], fn=m["fp_now"], xl=g[-1]["xfp"],
                                  sb=mean([r["snpp"] for r in be]), sn=mean([r["snpp"] for r in now]), ssn=mean([r["fp"] for r in g]), sx=mean([r["xfp"] for r in g]), rb=float(m["pos"] == "RB"), te=float(m["pos"] == "TE"), nx=nxt(p["rows"], W, 4, 3), **off))
            mg = max(3, math.ceil(W / 2))
            for p in SK:
                g = [r for r in p["rows"] if r["w"] <= W]
                if len(g) < mg: continue
                l2 = sorted(w for w in tw[g[-1]["tm"]] if w <= W)[-2:]
                if not any(r["w"] in l2 and r["tm"] == g[-1]["tm"] for r in g): continue
                f, x = mean([r["fp"] for r in g]), mean([r["xfp"] for r in g]); pp = prev.get(p["id"])
                if x >= 8: S.append(dict(y=y, W=W, id=p["id"], nm=p["n"], pos=p["pos"], f=f, x=x, gap=f - x, disc=len(g) / (len(g) + 1), f3=mean([r["fp"] for r in g[-3:]]), x3=mean([r["xfp"] for r in g[-3:]]), pp=pp or 0.0, nopp=float(pp is None),
                                         rb=float(p["pos"] == "RB"), te=float(p["pos"] == "TE"), nx=nxt(p["rows"], W, 5, 4)))
    prev = {i: mean([r["fp"] for r in p["rows"]]) for i, p in P.items() if len(p["rows"]) >= 8}
M, S = pd.DataFrame(M), pd.DataFrame(S)
if DRY:
    for D in (M, S): D["nx"] = D.groupby("y").nx.transform(lambda v: v.sample(frac=1, random_state=1).values)

def beyond(D, f):
    """next PPG minus what season PPG alone predicts (a line per position, fit on earlier seasons), and that same target for the training rows of each scored season"""
    act, fc = pd.Series(np.nan, index=D.index), {}
    for s in range(SCORE, LAST + 1):
        t = pd.Series(np.nan, index=D.index)
        for p in D.pos.unique():
            tr, a = D[(D.y < s) & (D.pos == p) & D.nx.notna()], D[(D.y <= s) & (D.pos == p)]; b = np.polyfit(tr[f], tr.nx, 1); t.loc[a.index] = a.nx - np.polyval(b, a[f])
        fc[s] = t; act.loc[D.index[D.y == s]] = t[D.y == s]
    return act, fc
def wf2(D, X, fc):
    o = pd.Series(np.nan, index=D.index)
    for s, t in fc.items():
        tr, te = D[(D.y < s) & t.notna()], D[D.y == s]; o.loc[te.index] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[X], t[tr.index]).predict(te[X])
    return o
def look(name, new, old, unit):
    per = (new - old).groupby(level="y").mean(); ys = per.index; bs = [per.loc[rng.choice(ys, len(ys))].mean() for _ in range(10000)]; lo, hi = np.percentile(bs, [5 / 3, 100 - 5 / 3]); up = int((per > 0).sum()); ok = lo > 0 and up >= 0.75 * len(ys)
    print(f"{name}: {old.mean():.3f} -> {new.mean():.3f} {unit} ({per.mean():+.3f} a season, k=3 range {lo:+.3f} to {hi:+.3f}), better in {up} of {len(ys)} seasons ({ys.min()}-{ys.max()}, {len(new)} list-weeks): {'PASS' if ok else 'fail'}")

A = M[M.n == 3].copy()
# ---- trade values, shipped window
SN = {}
def snaps(y, W):
    if (y, W) not in SN:
        d0 = H.week_date(y, W); v0, w0 = H.snapshot(d0 + dt.timedelta(days=7)); SN[(y, W)] = None
        if v0 is not None and not v0.empty and pd.Timestamp(w0).date() >= d0:
            s = pd.Timestamp(w0).date(); v1, w1 = H.snapshot(s + dt.timedelta(days=42))
            if v1 is not None and not v1.empty and pd.Timestamp(w1).date() >= s + dt.timedelta(days=28):
                a = v0[["key", "pos", "age", "value_2qb"]].merge(v1[["key", "pos", "value_2qb"]], on=["key", "pos"], suffixes=("0", "1")); a = a[a.value_2qb0 > 0]; a["lr"] = np.log(a.value_2qb1.clip(lower=1) / a.value_2qb0)
                if DRY: a["lr"] = a.lr.sample(frac=1, random_state=y * 100 + W).values
                SN[(y, W)] = a
    return SN[(y, W)]
def value(y, W, nm, pos, on):
    a = snaps(y, W)
    if a is None: return np.nan, np.nan
    me = a[(a.key == H.norm(nm)) & (a.pos == pos)]
    if me.empty: return np.nan, np.nan
    v, ag = me.value_2qb0.iloc[0], me.age.iloc[0]; pe = a[(a.pos == pos) & ~a.key.isin(on) & a.value_2qb0.between(.75 * v, 1.25 * v) & ((a.age - ag).abs() <= 2)]
    return (v, me.lr.iloc[0] - pe.lr.median()) if len(pe) >= 3 else (v, np.nan)
def add_value(D, on_of):
    on = {k: {H.norm(q) for q in on_of(g)} for k, g in D.groupby(["y", "W"])}; r = [value(t.y, t.W, t.nm, t.pos, on[(t.y, t.W)]) if t.y >= 2020 else (np.nan, np.nan) for t in D.itertuples()]
    return D.assign(v0=[a for a, _ in r], ex=[b for _, b in r])
U = A[(A.d >= 6)].copy(); U = add_value(U, lambda g: g[(g.d >= 8) & (g.hi >= 35)].nm)
CHEAP = 1500   # 4,100 on KTC's scale = 1,500 on this one (build_report.py, NUMBERS N120)
beat = lambda g: f"{100 * (g.ex.dropna() > 0).mean():.0f}% of {g.ex.notna().sum()}" if g.ex.notna().any() else "-"
ship = U[(U.d >= 8) & (U.hi >= 35)]; ship = ship.sort_values("d", ascending=False).groupby(["y", "W"]).head(15)
print(f"{'DRY RUN, SHUFFLED OUTCOMES' + chr(10) if DRY else ''}anchor: shipped riser list on trade values, 2020-2025: {beat(ship)} beat similar players at 6 weeks (on file: 69% of 220)")

print("\n## V1. BUY against WATCH")
T = ship[(ship[["xn", "xb"]].max(axis=1) >= 8) & (ship.xn > ship.xb)].copy(); T["buy"] = (T.exp >= 8) & (T.off15 == False); E = T[T.ex.notna()]; E = E.assign(w=(E.ex > 0).astype(float))
ids = E.id.unique(); df = lambda e: e[e.buy].w.mean() - e[~e.buy].w.mean(); G = {i: g for i, g in E.groupby("id")}
bs = [df(pd.concat([G[i] for i in rng.choice(ids, len(ids))])) for _ in range(3000)]; lo, hi = np.nanpercentile(bs, [5 / 3, 100 - 5 / 3])
print(f"BUY {beat(E[E.buy])}, WATCH {beat(E[~E.buy])}: {100 * df(E):+.0f} points (k=3 range {100 * lo:+.0f} to {100 * hi:+.0f}, {len(ids)} players, 2020-2025): {'PASS' if lo > 0 else 'fail'}")
for lab, g in (("small role (expect under 8), newest game fine", E[(E.exp < 8) & (E.off15 == False)]), ("newest game fell off", E[E.off15 == True])): print(f"    WATCH because of {lab}: {beat(g)}")

print("\n## V2. Movers picked by a forecast"); F35 = A[A.hi >= 35].copy(); X = ["xb", "xn", "fb", "fn", "xl", "sb", "sn", "ssn", "sx", "rb", "te"]; F35["bey"], fc = beyond(F35, "ssn"); F35["pred"] = wf2(F35, X, fc); F35 = F35[F35.y >= SCORE]
out = {"old": [], "new": []}
for (y, W), g in F35.groupby(["y", "W"]):
    for sg in (1, -1):
        h = g[g.d * sg > 0]; o = h[h.d * sg >= 8].assign(k=lambda t: t.d * sg).nlargest(15, "k"); q = h.assign(k=h.pred * sg).nlargest(len(o), "k")
        for c, l in (("old", o), ("new", q)): out[c].append(dict(y=y, W=W, sg=sg, gain=(sg * l.bey).mean(), same=len(set(o.id) & set(q.id)) / max(1, len(o)), hit=(sg * (l.nx - l.ssn) > 0)[l.nx.notna()].mean()))
o, q = (pd.DataFrame(out[c]).set_index(["y", "W", "sg"]) for c in ("old", "new")); look("V2 points moved the list's way", q.gain.groupby(["y", "W"]).mean(), o.gain.groupby(["y", "W"]).mean(), "PPG")
for sg, lab in ((1, "risers"), (-1, "fallers")): a, b = o.xs(sg, level="sg"), q.xs(sg, level="sg"); print(f"    {lab}: {a.gain.mean():+.2f} -> {b.gain.mean():+.2f} PPG beyond what his season average predicts; beat (or fell short of) that average {a.hit.mean():.0%} -> {b.hit.mean():.0%}; {a.same.mean():.0%} of the list is the same")

print("\n## V3. Running hot picked by a forecast"); Q = S[S.x >= 10].copy(); XS = ["f", "x", "disc", "f3", "x3", "pp", "nopp", "rb", "te"]; Q["bey"], fc = beyond(Q, "f"); Q["pred"] = -wf2(Q, XS, fc); Q = Q[Q.y >= SCORE]
top = lambda D, c, k=12: D.sort_values(c, ascending=False).groupby(["y", "W"]).head(k); drop = lambda D: (-D.bey).groupby([D.y, D.W]).mean()
o, q = top(Q, "gap"), top(Q, "pred"); look("V3 drop beyond what his average predicts", drop(q), drop(o), "PPG"); less = lambda D: ((D.f > D.nx)[D.nx.notna()]).mean(); print(f"    scored less from here: {less(o):.0%} -> {less(q):.0%}; {len(set(o.index) & set(q.index)) / len(o):.0%} of the list is the same")
hv = lambda D: add_value(D[D.y >= 2020].copy(), lambda g: g.nm); print(f"    trade value, beat similar players at 6 weeks: old list {beat(hv(o))}, forecast list {beat(hv(q))}")
print("  Self-test, lists differ: V2", f"{1 - pd.DataFrame(out['new']).same.mean():.0%}", "V3", f"{1 - len(set(o.index) & set(q.index)) / len(o):.0%}")

print("\n## Reports: each cut beside its neighbours, 2013-2025 (values 2020-2025). kept = share of the points change that lasted; right way = beat (or fell short of) his own season average")
def line(lab, D, sg):
    e = D[D.nx.notna()]; print(f"  {lab:34} {len(D) / 117:5.1f} a week | kept {((e.nx - e.fb).sum() / (e.fn - e.fb).sum()):4.0%} | right way {(sg * (e.nx - e.ssn) > 0).mean():4.0%} | 12+ next {(e.nx >= 12).mean():4.0%}" + (f" | values {beat(D)}" if "ex" in D else ""))
for c in (6, 8, 10, 12): line(f"risers, change {c}+" + (" (now)" if c == 8 else ""), U[(U.d >= c) & (U.hi >= 35)], 1)
for c in (6, 8, 10, 12): line(f"fallers, change {c}+" + (" (now)" if c == 8 else ""), A[(A.d <= -c) & (A.hi >= 35)], -1)
for c in (25, 35, 45): line(f"risers, floor {c}" + (" (now)" if c == 35 else ""), U[(U.d >= 8) & (U.hi >= c)], 1)
for n in (2, 3, 4): line(f"risers, last {n} games" + (" (now)" if n == 3 else ""), M[(M.n == n) & (M.d >= 8) & (M.hi >= 35)], 1)
for n in (2, 3, 4): line(f"fallers, last {n} games" + (" (now)" if n == 3 else ""), M[(M.n == n) & (M.d <= -8) & (M.hi >= 35)], -1)
R8 = U[(U.d >= 8) & (U.hi >= 35)]
for c in (10, 15, 20): line(f"fell off by {c}+" + (" (now)" if c == 15 else ""), R8[R8[f"off{c}"] == True], 1); line("   the rest", R8[R8[f"off{c}"] == False], 1)
for c in (8, 10, 12):
    z = S[S.x >= c]; h, k = top(z, "gap"), z.assign(g2=-z.gap); k = top(k, "g2"); e = lambda D: D[D.nx.notna()]
    print(f"  hot / cold, {c}+ xFP{' (now)' if c == 10 else ''}: hot gave back {((e(h).f - e(h).nx).sum() / (e(h).f - e(h).x).sum()):.0%}, scored less {(e(h).nx < e(h).f).mean():.0%} | cold closed {((e(k).nx - e(k).f).sum() / (e(k).x - e(k).f).sum()):.0%}, scored more {(e(k).nx > e(k).f).mean():.0%}")
print("  BUY line on trade values (newest game fine):"); N = T[T.off15 == False]
for c in (6, 8, 10, 12): g, l = N[N.exp >= c], N[N.exp < c]; print(f"    expect next {c}+{' (now)' if c == 8 else ''}: {beat(g)} beat similar players; under it {beat(l)}")
for lab, g in (("cheap", N[N.v0 < CHEAP]), ("priced", N[N.v0 >= CHEAP])): print(f"    {lab}: all {beat(g)}; expect 8+ {beat(g[g.exp >= 8])}; under 8 {beat(g[g.exp < 8])}")
print(f"\nrows: movers {len(A)} (3-game window), {A.id.nunique()} players; hot / cold pool {len(S[S.x >= 10])} player-weeks, {S[S.x >= 10].id.nunique()} players")
