"""J70 third set (PLAN3.md, filed with this file). python3 -W ignore lab3.py REPO FEATS RAW (--dev | --confirm | --last | --qb) [--dry]"""
import os, sys, json
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
HERE = os.path.dirname(os.path.abspath(__file__)); REPO, FEATS, RAW = sys.argv[1:4]; MODE = [a for a in ("--dev", "--confirm", "--last", "--qb") if a in sys.argv]; assert len(MODE) == 1; MODE = MODE[0]
SRC = open(os.path.join(HERE, "lab.py")).read(); CUT = '\nL = {k: [] for k in "ABCD"}'; keep = sys.argv; sys.argv = [keep[0], REPO, "none"] + (["--dry"] if "--dry" in keep else [])
if MODE != "--qb": exec(compile(SRC.split(CUT)[0], "lab.py", "exec"))   # D (rows), bx, bp, fc, X, pred: exactly as scored before
else: exec(compile(SRC.split("\nR = []")[0], "lab.py", "exec"))
sys.argv = keep; DEV, CON, MOVE = range(2016, 2022), range(2022, 2026), 8
def blocks(per, k=4, n=10000):
    """list-week differences (index y, W) resampled in runs of k weeks inside a season"""
    B = [g.values[i:i + k] for _, g in per.groupby(level="y") for i in range(0, len(g), k)]; out = []
    for _ in range(n): c = [B[i] for i in rng.integers(0, len(B), len(B))]; out.append(np.concatenate(c).mean())
    return np.percentile(out, [5, 95])

if MODE != "--qb":
    def extras(y):
        d, P = br.load_stats(ROOT, y); tc = br.team_carries(P); SK = {i: p for i, p in P.items() if p["pos"] in br.UTIL_W}; F, T = pd.read_pickle(f"{FEATS}/f_{y}.pkl"); C = ["car", "tgt", "i10c", "ezt", "cc", "ct", "lt", "h2o", "h1o"]
        f = {(t.id, t.w): t for t in F.itertuples()}; tt = {(t.tm, t.w): t for t in T.itertuples()}; by = {}
        for i, p in SK.items():
            for r in p["rows"]: by.setdefault(r["tm"], {}).setdefault(i, []).append(r)
        def sh(i, rows, c, team=None):
            a = sum(getattr(f.get((i, r["w"])), c, 0) or 0 for r in rows); b = sum(getattr(tt.get((r["tm"], r["w"])), team or c, 0) or 0 for r in rows); return a / b if b else 0.0
        o = []
        for t in D[D.y == y].itertuples():
            p = SK[t.id]; g = [r for r in p["rows"] if r["w"] <= t.W]; now = [r for r in g if t.W - 3 <= r["w"]][-3:]; be = g[:len(g) - len(now)]; nw = now[-1]; e = dict(ix=t.Index)
            for w, rows in (("b", be), ("n3", now), ("n1", [nw])):
                for c in ("i10c", "ezt", "cc", "ct", "lt"): e[f"{w}_{c}"] = sh(t.id, rows, c)
            for w, rows in (("n3", now), ("n1", [nw])): e[f"{w}_half"] = sh(t.id, rows, "h2o") - sh(t.id, rows, "h1o")
            for w, rows in (("b", be), ("n3", now)): z = [tt[(r["tm"], r["w"])] for r in rows if (r["tm"], r["w"]) in tt]; e[f"{w}_plays"] = mean([q.plays for q in z]) if z else 63.; e[f"{w}_dbr"] = sum(q.db for q in z) / max(1, sum(q.plays for q in z)) if z else .6
            m2 = meas(g[-2:], tc); e |= {f"n2_{k}": m2[k] for k in MEAS}
            vt = vc = bkx = 0.0
            for j, rs in by[nw["tm"]].items():
                if j == t.id: continue
                bf = [r for r in rs if r["w"] < nw["w"]]
                if len(bf) < 2 or not any(nw["w"] - 4 <= r["w"] for r in bf): continue
                played = any(r["w"] == nw["w"] for r in rs); u = meas(bf, tc)
                if not played: vt += u["tsh"]; vc += u["rsh"] if SK[j]["pos"] == "RB" else 0
                elif SK[j]["pos"] == t.pos and not any(nw["w"] - 2 <= r["w"] < nw["w"] for r in rs) and u["xfp"] >= 5: bkx = max(bkx, u["xfp"])
            o.append(e | dict(vt=vt, vc=vc, bkx=bkx, outx=float(t.out)))
        return pd.DataFrame(o).set_index("ix")
    import hashlib
    CACHE = f"{FEATS}/extras_{hashlib.md5((SRC + open(os.path.abspath(__file__)).read().split('    def extras(y):')[1].split('    import hashlib')[0]).encode()).hexdigest()[:10]}.pkl"   # inputs only, no outcomes; a new name whenever the code that makes them changes
    if not os.path.exists(CACHE): pd.concat([extras(y) for y in range(FIRST, LAST + 1)]).to_pickle(CACHE + f".{os.getpid()}"); os.replace(CACHE + f".{os.getpid()}", CACHE)
    EX = pd.read_pickle(CACHE); assert len(EX) == len(D) and EX.index.equals(D.index) and not set(EX.columns) & set(D.columns), "an input shares a name with a column of lab.py"
    D = D.join(EX); pv = []
    for y in range(FIRST, LAST + 1):
        _, P0 = br.load_stats(ROOT, y - 1); a = {i: mean([r["fp"] for r in p["rows"]]) for i, p in P0.items() if len(p["rows"]) >= 8}; ro = pd.read_csv(f"{RAW}/ros_{y}.csv", low_memory=False); ro = ro[ro.gsis_id.notna()].drop_duplicates("gsis_id").set_index("gsis_id")
        z = D[D.y == y]; pv.append(pd.DataFrame(dict(pp=[a.get(i, 0.) for i in z.id], nopp=[float(i not in a) for i in z.id], dn=np.log(ro.draft_number.reindex(z.id).fillna(260).clip(1, 260).values.astype(float)), exp_y=ro.years_exp.reindex(z.id).fillna(3).clip(0, 10).values.astype(float)), index=z.index))
    D = D.join(pd.concat(pv)); W3 = lambda c: [f"{w}_{c}" for w in ("b", "n3", "n1")]
    G = dict(mates=["outx", "vt", "vc", "bkx"], redzone=W3("i10c") + W3("ezt"), clean=W3("cc") + W3("ct"), passdown=W3("lt"), halves=["n3_half", "n1_half"], volume=["b_plays", "n3_plays", "b_dbr", "n3_dbr"], last2=[f"n2_{k}" for k in MEAS], prior=["pp", "nopp", "dn", "exp_y"], points=W3("fp"))
    f0 = D.columns
    if "b_fp" not in f0:   # lab.py keeps the five usage measures only; the points windows are added here
        z = []
        for y in range(FIRST, LAST + 1):
            _, P = br.load_stats(ROOT, y)
            for t in D[D.y == y].itertuples(): g = [r for r in P[t.id]["rows"] if r["w"] <= t.W]; now = [r for r in g if t.W - 3 <= r["w"]][-3:]; z.append((t.Index, mean([r["fp"] for r in g[:len(g) - len(now)]]), mean([r["fp"] for r in now]), now[-1]["fp"]))
        D = D.join(pd.DataFrame(z, columns=["ix", "b_fp", "n3_fp", "n1_fp"]).set_index("ix"))
    ALL = [c for v in G.values() for c in v]; assert D[ALL].notna().all().all() and all(D[c].std() > 0 for c in ALL), "a new input is empty or constant"
    def fit(cols, form, years):
        o = pd.Series(np.nan, index=D.index)
        for s in years:
            t = fc[s]
            for p in ("RB", "WR", "TE"):
                tr, te = D[(D.y < s) & (D.pos == p) & t.notna()], D[(D.y == s) & (D.pos == p)]; q = []
                if form in ("ridge", "both"): q.append(make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[cols], t[tr.index]).predict(te[cols]))
                if form in ("trees", "both"): q.append(HistGradientBoostingRegressor(max_iter=200, max_depth=3, learning_rate=.05, min_samples_leaf=40, random_state=1).fit(tr[cols], t[tr.index]).predict(te[cols]))
                o.loc[te.index] = np.mean(q, 0)
        return o
    def lists(pred, years):
        o = []
        for (y, W), g in D[D.y.isin(years)].assign(pr=pred).groupby(["y", "W"]):
            for sg in (1, -1):
                n = min(15, int((g.floorA & (g.d * sg >= 8)).sum())); f = g[g.floor & ((g.u3 * sg >= MOVE) | (g.u1 * sg >= MOVE)) & (g.pr * sg > 0)]; f = f if sg > 0 else f[~f.low.astype(bool)]; o.append(f.assign(sg=sg, k=f.pr * sg).nlargest(n, "k"))
        return pd.concat(o)
    gain = lambda l, c: (l[c] * l.sg).groupby([l.y, l.W, l.sg]).mean().groupby(["y", "W"]).mean()
    def sq(pred, years): z = D[D.y.isin(years) & D.floor & D.bx.notna()]; return ((z.bx - pred[z.index]) ** 2).groupby(z.y).mean()
    CHOSEN = os.path.join(HERE, "out", "chosen.json")

if MODE == "--dev":
    b = fit(X, "ridge", DEV); assert np.allclose(b[D.y.isin(DEV)], D.pred[D.y.isin(DEV)]); lb, sb = lists(b, DEV), sq(b, DEV); g0, p0 = gain(lb, "bx"), gain(lb, "bp")
    print(f"{'DRY RUN' + chr(10) if DRY else ''}Exploring on {DEV[0]}-{DEV[-1]} only. E's forecast: list gain {g0.mean():+.3f}, real points {p0.mean():+.3f}, squared miss {sb.mean():.3f}, R2 {1 - sb.mean() / sq(b * 0, DEV).mean():.3f}"); take = []
    V = [(k, X + v, "ridge") for k, v in G.items()] + [("all groups", X + ALL, "ridge"), ("trees", X, "trees"), ("ridge + trees", X, "both"), ("trees, all groups", X + ALL, "trees"), ("ridge + trees, all groups", X + ALL, "both")]
    for k, cols, form in V:
        q = fit(cols, form, DEV); l = lists(q, DEV); s, g, r = sq(q, DEV), gain(l, "bx"), gain(l, "bp"); dy = (g - g0).groupby(level="y").mean(); ok = s.mean() < sb.mean() and dy.mean() > 0 and (dy > 0).sum() >= 4; same = l.index.isin(lb.index).mean()
        print(f"  {k:26} squared miss {s.mean() - sb.mean():+.3f} (better in {(s < sb).sum()} of 6) | list gain {dy.mean():+.3f} (better in {(dy > 0).sum()} of 6) | real points {(r - p0).mean():+.3f} | {same:.0%} same names{'  <- qualifies' if ok else ''}"); take += [k] if ok else []
    gr = [k for k in take if k in G]; form = "trees" if "trees" in take and "ridge + trees" not in take else "both" if "ridge + trees" in take else "ridge"
    q = fit(X + [c for k in gr for c in G[k]], form, DEV); l = lists(q, DEV); print(f"chosen by the rule: groups {gr}, form {form}; on these same seasons list gain {(gain(l, 'bx') - g0).mean():+.3f}, squared miss {sq(q, DEV).mean() - sb.mean():+.3f}")
    if not DRY: json.dump(dict(groups=gr, form=form), open(CHOSEN, "w"))

if MODE == "--confirm":
    ch = json.load(open(CHOSEN)) if not DRY else dict(groups=["mates"], form="ridge"); assert ch["groups"] or ch["form"] != "ridge", "nothing qualified: no test"
    b, q = D.pred, fit(X + [c for k in ch["groups"] for c in G[k]], ch["form"], CON); lb, l = lists(b, CON), lists(q, CON); d = gain(l, "bx") - gain(lb, "bx"); per = d.groupby(level="y").mean(); lo, hi = blocks(d); pp = (gain(l, "bp") - gain(lb, "bp")).mean(); s = sq(q, CON) - sq(b, CON)
    assert l.index.isin(lb.index).mean() < .97, "the challenger changes almost nothing"
    print(f"{'DRY RUN' + chr(10) if DRY else ''}Look 5, {ch}, {CON[0]}-{CON[-1]}: list gain {gain(lb, 'bx').mean():+.3f} -> {gain(l, 'bx').mean():+.3f} ({d.mean():+.3f}, 90% range {lo:+.3f} to {hi:+.3f}), better in {(per > 0).sum()} of 4 seasons; real points {pp:+.3f}; squared miss {s.mean():+.3f}, better in {(s < 0).sum()} of 4; {l.index.isin(lb.index).mean():.0%} same names: "
          f"{'PASS' if lo > 0 and (per > 0).sum() >= 3 and pp >= 0 else 'fail'}")

if MODE == "--last":
    pr = D.pred.copy()
    for s in range(2014, SCORE):   # earlier seasons' own lists for the first scored season to train on: forecasts fit on the seasons before each
        t = pd.Series(np.nan, index=D.index)
        for p in ("RB", "WR", "TE"):
            tr = D[(D.y < s) & (D.pos == p) & D.nx.notna()]; bb = np.polyfit(tr.sx, tr.nx, 1); te = D[(D.y == s) & (D.pos == p)]; pr.loc[te.index] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[X], tr.nx - np.polyval(bb, tr.sx)).predict(te[X])
    l = lists(pr, range(2014, LAST + 1)); l = l[l.nx.notna()].copy(); l["hit"] = ((l.nx - l.sx) * l.sg > 0).astype(float); l["pull"] = l.sg * (l.sx - l.groupby("pos").sx.transform("mean")); l["fk"] = l.pr * l.sg; l["pc"] = l["flat"] = np.nan
    for s in range(SCORE, LAST + 1):
        for sg in (1, -1): tr, te = l[(l.y < s) & (l.sg == sg)], l[(l.y == s) & (l.sg == sg)]; l.loc[te.index, "pc"] = LogisticRegression(C=1).fit(tr[["fk", "pull"]], tr.hit).predict_proba(te[["fk", "pull"]])[:, 1]; l.loc[te.index, "flat"] = LogisticRegression(C=1).fit(tr[["pull"]], tr.hit).predict_proba(te[["pull"]])[:, 1]
    e = l[l.y >= SCORE].copy(); e["df"] = (e.pc - e.hit) ** 2 - (e.flat - e.hit) ** 2; ids = e.id.unique(); gg = {i: g.df.values for i, g in e.groupby("id")}; bs = [np.concatenate([gg[i] for i in rng.choice(ids, len(ids))]).mean() for _ in range(3000)]; lo, hi = np.percentile(bs, [5, 95]); per = e.groupby("y").df.mean()
    e["bin"] = pd.qcut(e.pc, 5, labels=False); t = e.groupby("bin").agg(said=("pc", "mean"), got=("hit", "mean"), n=("hit", "size")); off = (t.said - t.got).abs().max()
    print(f"{'DRY RUN' + chr(10) if DRY else ''}Look 6, chance it lasts, {SCORE}-{LAST}, {len(e)} listed players: Brier, his average alone -> with the forecast {((e.flat - e.hit) ** 2).mean():.4f} -> {((e.pc - e.hit) ** 2).mean():.4f} ({e.df.mean():+.4f}, 90% range {lo:+.4f} to {hi:+.4f}), better in {(per < 0).sum()} of {len(per)} seasons; worst fifth off by {100 * off:.0f} points: "
          f"{'PASS' if hi < 0 and (per < 0).mean() >= .75 and off <= .07 else 'fail'}"); print("  " + "; ".join(f"said {r.said:.0%} got {r.got:.0%} ({r.n:.0f})" for r in t.itertuples()))
    for sg, nm in ((1, "risers"), (-1, "fallers")): z = e[e.sg == sg]; print(f"  {nm}: held {z.hit.mean():.0%} of {len(z)}; by position " + ", ".join(f"{p} {z[z.pos == p].hit.mean():.0%} (said {z[z.pos == p].pc.mean():.0%})" for p in ("RB", "WR", "TE")))

if MODE == "--qb":
    KQ = ["px", "rx", "car", "att", "snap"]; R = []
    for y in range(FIRST, LAST + 1):
        _, P = br.load_stats(ROOT, y); Q = {i: p for i, p in P.items() if p["pos"] == "QB"}
        mq = lambda rows: dict(px=mean([r["pxfp"] for r in rows]), rx=mean([r["rxfp"] for r in rows]), car=mean([r["car"] for r in rows]), att=mean([r["att"] for r in rows]), snap=mean([r["snpp"] for r in rows]), fp=mean([r["fp"] for r in rows]))
        for i, p in Q.items():
            rows = [r for r in p["rows"] if r["att"] >= 10 or r["snpp"] >= 50]   # games he really quarterbacked
            for W in WK:
                g = [r for r in rows if r["w"] <= W]; now = [r for r in g if W - 3 <= r["w"]][-3:]; be = g[:len(g) - len(now)]
                if len(now) < 2 or now[-1]["w"] < W - 1 or len(be) < 3: continue
                fu = [r for r in rows if W < r["w"] <= W + 4][:3]; b, n3, n1, s = mq(be), mq(now), mq(now[-1:]), mq(g); nx = mq(fu) if len(fu) >= 2 else None
                R.append(dict(y=y, W=W, id=i, sx=s["px"] + s["rx"], sp=s["fp"], srx=s["rx"], d3=n3["px"] + n3["rx"] - b["px"] - b["rx"], d1=n1["px"] + n1["rx"] - s["px"] - s["rx"], dr=n3["rx"] - b["rx"], nx=nx["px"] + nx["rx"] if nx else np.nan, np_=nx["fp"] if nx else np.nan, nrx=nx["rx"] if nx else np.nan, **{f"{a}_{k}": v[k] for a, v in (("b", b), ("n3", n3), ("n1", n1)) for k in KQ}))
    D = pd.DataFrame(R); XQ = [f"{a}_{k}" for a in ("b", "n3", "n1") for k in KQ]; assert D[["b_px", "b_rx"]].mean().min() > 0
    if DRY:
        for y, ix in D.groupby("y").groups.items(): D.loc[ix, ["nx", "np_", "nrx"]] = D.loc[rng.permutation(ix), ["nx", "np_", "nrx"]].values
    for a, f, o in (("nx", "sx", "bx"), ("np_", "sp", "bp")):
        D[o] = np.nan
        for s in range(SCORE, LAST + 1): tr = D[(D.y < s) & D[a].notna()]; te = D[D.y == s]; D.loc[te.index, o] = te[a] - np.polyval(np.polyfit(tr[f], tr[a], 1), te[f])
    D["pred"] = np.nan
    for s in range(SCORE, LAST + 1): tr, te = D[(D.y < s) & D.nx.notna()], D[D.y == s]; D.loc[te.index, "pred"] = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(tr[XQ], tr.nx - np.polyval(np.polyfit(tr.sx, tr.nx, 1), tr.sx)).predict(te[XQ])
    A, C = [], []
    for (y, W), g in D[D.y >= SCORE].groupby(["y", "W"]):
        for sg in (1, -1): A.append(g[g.d3 * sg > 0].assign(sg=sg, k=g.d3 * sg).nlargest(5, "k")); C.append(g[((g.d3 * sg > 0) | (g.d1 * sg > 0)) & (g.pred * sg > 0)].assign(sg=sg, k=g.pred * sg).nlargest(5, "k"))
    A, C = pd.concat(A), pd.concat(C); gain = lambda l, c: (l[c] * l.sg).groupby([l.y, l.W, l.sg]).mean().groupby(["y", "W"]).mean()
    per = (gain(C, "bx") - gain(A, "bx")).groupby(level="y").mean(); bs = per.values[rng.integers(0, len(per), (10000, len(per)))].mean(1); lo, hi = np.percentile(bs, [5, 95]); own = gain(C, "bx").groupby(level="y").mean()
    print(f"{'DRY RUN' + chr(10) if DRY else ''}Look 7, QBs, {SCORE}-{LAST}, {len(A)} places: expected points the list's way {gain(A, 'bx').mean():+.2f} -> {gain(C, 'bx').mean():+.2f} ({per.mean():+.3f}, 90% range {lo:+.3f} to {hi:+.3f}), better in {(per > 0).sum()} of {len(per)}; real points {gain(A, 'bp').mean():+.2f} -> {gain(C, 'bp').mean():+.2f}; own gain above 0 in {(own > 0).sum()} of {len(own)}: "
          f"{'PASS' if lo > 0 and (per > 0).mean() >= .75 and own.mean() > 0 else 'fail'}")
    e = D[D.nrx.notna()]; print("  report, QB rushing: of a change of 1.5+ expected rushing points a game (last 3 games against earlier), " + "; ".join(f"{nm} {((z.nrx - z.b_rx).sum() / z.dr.sum()):.0%} was still there over the next 3 ({len(z)})" for nm, z in (("up", e[e.dr >= 1.5]), ("down", e[e.dr <= -1.5]))))
