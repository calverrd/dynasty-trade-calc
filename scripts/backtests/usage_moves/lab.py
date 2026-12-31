"""Which weekly usage changes last? (PLAN.md, filed with this file). python3 -W ignore lab.py REPO DP_GIT_CLONE [--dry]   (--dry shuffles every outcome)"""
import datetime as dt, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
ROOT, DP = sys.argv[1:3]; DRY = "--dry" in sys.argv; rng = np.random.default_rng(1229)
sys.path[:0] = [os.path.join(ROOT, "scripts/report"), os.path.join(ROOT, "scripts/backtests/scout_trade_values")]
import build_report as br, t4_helpers as H
H.DP = DP; FIRST, SCORE, LAST, WK = 2013, 2016, 2025, range(5, 14)
mean = lambda v: float(np.mean(v)) if len(v) else np.nan
MEAS = ["snap", "rsh", "tsh", "aysh", "xfp"]

def meas(rows, tc):
    """a window's average usage and points"""
    m = lambda k: sum(float(r[k] or 0) for r in rows) / len(rows)
    rsh = sum((r["car"] / tc[(r["w"], r["tm"])]) if tc.get((r["w"], r["tm"])) else 0 for r in rows) / len(rows)
    return dict(snap=m("snpp"), rsh=rsh, tsh=m("tsh"), aysh=m("aysh"), xfp=m("xfp"), fp=m("fp"))
def usage(pos, v):
    """the role score without its points term (and without the constant and the 0-100 clip): NUMBERS N35's weights"""
    M = br.UTIL_W[pos]; return 100 * sum(w * v[k] for w, k in zip(M["w"][:4], ("snap", "rsh", "tsh", "aysh"))) / M["top"]

R = []
for y in range(FIRST, LAST + 1):
    d, P = br.load_stats(ROOT, y); tc = br.team_carries(P); SK = {i: p for i, p in P.items() if p["pos"] in br.UTIL_W}; tw, team = {}, {}
    for i, p in SK.items():
        for r in p["rows"]: tw.setdefault(r["tm"], set()).add(r["w"]); team.setdefault((r["tm"], p["pos"]), {}).setdefault(i, []).append(r)
    for W in WK:
        ship = {}
        for m in br.movers(list(SK.values()), W, tc): ship.setdefault((m["n"], m["pos"], m["tm"]), []).append(m)
        for i, p in SK.items():
            g = [r for r in p["rows"] if r["w"] <= W]; now = [r for r in g if W - 3 <= r["w"]][-3:]
            if len(now) < 2 or now[-1]["w"] < W - 1: continue
            be = g[:len(g) - len(now)]
            if len(be) < 3: continue
            pos, nw = p["pos"], now[-1]; b, n3, n1, n2, e1, s = (meas(x, tc) for x in (be, now, [nw], g[-2:], g[:-1], g)); e2 = meas(g[:-2], tc)
            rb, r3, r1 = (br.role(pos, x, tc)["score"] for x in (be, now, [nw]))
            fut = [r for r in p["rows"] if W < r["w"] <= W + 4][:3]; ok = len(fut) >= 2; nx = meas(fut, tc) if ok else None
            sm = ship.get((p["n"], pos, nw["tm"]), []); d_ship = sm[0]["d"] if len(sm) == 1 else np.nan   # the production function's own number
            if len(sm) == 1: assert abs(d_ship - (r3 - rb)) < 0.11, (y, W, p["n"])
            out = max((mean([r["xfp"] for r in o if r["w"] < nw["w"]]) for j, o in team[(nw["tm"], pos)].items() if j != i and sum(r["w"] < nw["w"] for r in o) >= 2 and all(r["w"] != nw["w"] for r in o)
                       and any(nw["w"] - 4 <= r["w"] < nw["w"] for r in o)), default=0)   # best absent teammate's usual workload (played inside the 4 weeks before)
            nt = sorted(w for w in tw[nw["tm"]] if w > nw["w"])[:1]; nxt = next((r for r in p["rows"] if r["w"] > nw["w"]), None)
            row = dict(y=y, W=W, id=i, nm=p["n"], pos=pos, d=d_ship, floorA=max(rb, r3) >= 35, floor=max(rb, r3, r1) >= 35, ds=r3 - rb, u3=usage(pos, n3) - usage(pos, b), u1=usage(pos, n1) - usage(pos, e1), u2=usage(pos, n2) - usage(pos, e2),
                       ub=usage(pos, b), ue1=usage(pos, e1), ue2=usage(pos, e2), unx=usage(pos, nx) if ok else np.nan, sx=s["xfp"], sp=s["fp"], nx=nx["xfp"] if ok else np.nan, np_=nx["fp"] if ok else np.nan, out=out, low=nw["snpp"] <= .5 * e1["snap"] and e1["snap"] >= 40,
                       missed=bool(nt and nw["w"] == W and not any(r["w"] == nt[0] for r in p["rows"])) if nt and nw["w"] == W else np.nan, back=(nxt["snpp"] >= .8 * e1["snap"]) if nxt else np.nan)
            for k in MEAS: row |= {f"b_{k}": b[k], f"n3_{k}": n3[k], f"n1_{k}": n1[k], f"e1_{k}": e1[k], f"nx_{k}": nx[k] if ok else np.nan}
            R.append(row)
D = pd.DataFrame(R)
if DRY:
    c = ["nx", "np_", "unx"] + [f"nx_{k}" for k in MEAS]
    for y, ix in D.groupby("y").groups.items(): D.loc[ix, c] = D.loc[rng.permutation(ix), c].values

def beyond(act, f):
    """actual minus what the season average alone predicts (a line per position, earlier seasons); and the same target for each scored season's training rows"""
    o, fc = pd.Series(np.nan, index=D.index), {}
    for s in range(SCORE, LAST + 1):
        t = pd.Series(np.nan, index=D.index)
        for p in D.pos.unique():
            tr, a = D[(D.y < s) & (D.pos == p) & D[act].notna()], D[(D.y <= s) & (D.pos == p)]; b = np.polyfit(tr[f], tr[act], 1); t.loc[a.index] = a[act] - np.polyval(b, a[f])
        fc[s] = t; o.loc[D.index[D.y == s]] = t[D.y == s]
    return o, fc
D["bx"], fc = beyond("nx", "sx"); D["bp"], _ = beyond("np_", "sp"); X = [f"{a}_{k}" for a in ("b", "n3", "n1") for k in MEAS]; D["pred"] = np.nan
for s, t in fc.items():
    for p in D.pos.unique():
        tr, te = D[(D.y < s) & (D.pos == p) & t.notna()], D[(D.y == s) & (D.pos == p)]; D.loc[te.index, "pred"] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[X], t[tr.index]).predict(te[X])

L = {k: [] for k in "ABCD"}
for (y, W), g in D[D.y >= SCORE].groupby(["y", "W"]):
    for sg in (1, -1):
        a = g[g.floorA & (g.d * sg >= 8)].assign(k=lambda t: t.d * sg).nlargest(15, "k"); f = g[g.floor]
        for c, l in (("A", a), ("B", f[f.u3 * sg > 0].assign(k=lambda t: t.u3 * sg).nlargest(len(a), "k")), ("C", f[(f.u3 * sg > 0) | (f.u1 * sg > 0)].assign(k=lambda t: t.pred * sg).nlargest(len(a), "k")),
                     ("D", f[f.u1 * sg > 0].assign(k=lambda t: t.u1 * sg).nlargest(len(a), "k"))): L[c].append(l.assign(sg=sg, same=l.id.isin(a.id)))
L = {c: pd.concat(v) for c, v in L.items()}
print(f"{'DRY RUN, SHUFFLED OUTCOMES' + chr(10) if DRY else ''}rows {len(D)} player-weeks, {D.id.nunique()} players, {FIRST}-{LAST}; lists scored {SCORE}-{LAST}, recap Weeks {WK[0]}-{WK[-1]}, {len(L['A'].groupby(['y', 'W']))} list-weeks, {len(L['A'])} places")
gain = lambda l, c, sg=None: (l[c] * l.sg)[l.sg == sg if sg else slice(None)].groupby([l.y, l.W, l.sg]).mean().groupby(["y", "W"]).mean()
NAME = dict(A="shipped (role score with points, 3 games)", B="usage only, 3 games", C="usage forecast", D="usage only, newest game")
for c in "ABCD":
    l = L[c]; hit = ((l.nx - l.sx) * l.sg > 0)[l.nx.notna()]
    print(f"\n{c}. {NAME[c]}: expected points moved the list's way {gain(l, 'bx').mean():+.2f} a game beyond his average (risers {gain(l, 'bx', 1).mean():+.2f}, fallers {gain(l, 'bx', -1).mean():+.2f}); real points {gain(l, 'bp').mean():+.2f}; "
          f"right way {hit[l.sg == 1].mean():.0%} risers, {hit[l.sg == -1].mean():.0%} fallers; {l.same.mean():.0%} of the places are on A; later games on file {l.nx.notna().mean():.0%}")
    if c == "A": continue
    assert l.same.mean() < .95, "variant changes almost nothing"
    per = (gain(l, "bx") - gain(L["A"], "bx")).groupby(level="y").mean(); pp = (gain(l, "bp") - gain(L["A"], "bp")).mean(); bs = per.values[rng.integers(0, len(per), (10000, len(per)))].mean(1); lo, hi = np.percentile(bs, [5 / 3, 100 - 5 / 3]); up = int((per > 0).sum())
    print(f"   against A: {per.mean():+.3f} (k=3 range {lo:+.3f} to {hi:+.3f}), better in {up} of {len(per)} seasons; real points {pp:+.3f}: {'PASS' if lo > 0 and up >= .75 * len(per) and pp >= 0 else 'fail'}")
    print("   by position: " + "; ".join(f"{p} {(l.bx * l.sg)[l.pos == p].mean():+.2f} (A {(L['A'].bx * L['A'].sg)[L['A'].pos == p].mean():+.2f}), {(l.pos == p).mean():.0%} of places" for p in ("RB", "WR", "TE")))

E = D[D.nx.notna() & D.floor]; kept = lambda e, a, b, n: (e[n] - e[b]).sum() / (e[a] - e[b]).sum()
print(f"\n## Reports ({FIRST}-{LAST}, recap Weeks {WK[0]}-{WK[-1]}, 2+ later games)\n(a) share of a change still there over the next 3 games (usage-only score, change of 8+)")
for sg, nmz in ((1, "up"), (-1, "down")):
    print(f"  {nmz}: " + "; ".join(f"{w} {((e.unx - e[b]).sum() / e[u].sum()):.0%} of {len(e)}" for w, u, b in (("newest game", "u1", "ue1"), ("last 2", "u2", "ue2"), ("last 3", "u3", "ub")) for e in [E[E[u] * sg >= 8]]))
    for k, th, lab in (("snap", 15, "snap share 15+"), ("rsh", .15, "carry share 15+"), ("tsh", .08, "target share 8+")):
        print(f"    one game, {lab}: " + "; ".join(f"{p} {kept(e, 'n1_' + k, 'e1_' + k, 'nx_' + k):.0%} of {len(e)}" for p in (("RB",) if k == "rsh" else ("RB", "WR", "TE")) for e in [E[(E.pos == p) & ((E["n1_" + k] - E["e1_" + k]) * sg >= th)]]))
J = E[E.u1 >= 15]
print("(b) one-game jumps of 15+: " + "; ".join(f"{lab} kept {((e.unx - e.ue1).sum() / e.u1.sum()):.0%} of {len(e)}" for lab, e in (("teammate missed that game", J[J.out >= 5]), ("no such teammate out", J[J.out < 5]))))
for p in ("RB", "WR", "TE"): print(f"    {p}: " + "; ".join(f"{lab} {((e.unx - e.ue1).sum() / e.u1.sum()):.0%} of {len(e)}" for lab, e in (("teammate out", J[(J.pos == p) & (J.out >= 5)]), ("not", J[(J.pos == p) & (J.out < 5)]))))
A = L["A"]; A = A.assign(pts=(1 - A.u3 / A.ds)); print(f"(c) shipped list: points are {A.pts.median():.0%} of a typical change")
for sg, nmz in ((1, "risers"), (-1, "fallers")):
    print(f"  {nmz}: " + "; ".join(f"{lab} ({len(e)}): expected points {(e.bx * sg).mean():+.2f}, real points {(e.bp * sg).mean():+.2f}" for lab, e in (("half or more from points", A[(A.sg == sg) & (A.pts >= .5)]), ("mostly usage", A[(A.sg == sg) & (A.pts < .5)]))))
Z = D[D.low & D.missed.notna()]; print(f"(d) newest game under half his usual snaps ({len(Z)}): {Z.missed.astype(float).mean():.0%} missed the team's next game; of those who played again, {Z.back.dropna().astype(float).mean():.0%} were back to 80% of usual snaps (everyone else: missed {D[~D.low & D.missed.notna()].missed.astype(float).mean():.0%}, back {D[~D.low].back.dropna().astype(float).mean():.0%})")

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
print("(e) trade values, 2020-2025: share of each list's risers that beat similar players over 6 weeks (shipped, on file: 69% of 220)")
for c in "ABCD":
    ex, v = [], []
    for (y, W), g in L[c][(L[c].sg == 1) & (L[c].y >= 2020)].groupby(["y", "W"]):
        a = snaps(y, W); on = {H.norm(q) for q in g.nm}
        if a is None: continue
        for t in g.itertuples():
            me = a[(a.key == H.norm(t.nm)) & (a.pos == t.pos)]
            if me.empty: continue
            v0, ag = me.value_2qb0.iloc[0], me.age.iloc[0]; pe = a[(a.pos == t.pos) & ~a.key.isin(on) & a.value_2qb0.between(.75 * v0, 1.25 * v0) & ((a.age - ag).abs() <= 2)]
            if len(pe) >= 3: ex.append(me.lr.iloc[0] - pe.lr.median()); v.append(v0)
    ex, v = np.array(ex), np.array(v); print(f"  {c}: {(ex > 0).mean():.0%} of {len(ex)}; under 4,100 on KTC's scale {(ex[v < 1500] > 0).mean():.0%} of {(v < 1500).sum()}, above {(ex[v >= 1500] > 0).mean():.0%} of {(v >= 1500).sum()}")
