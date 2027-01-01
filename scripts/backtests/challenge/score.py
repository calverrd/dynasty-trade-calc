#!/usr/bin/env python3
"""The challenge's counts, written before any result (PLAN.md, "The counts, whole"). Every choice is made here, so nobody makes one in 2028.
usage: python3 -W ignore score.py --rivals SITE DATE        rivals_DATE.csv, once, and its sha256: each locked man's odds from his draft slot alone, and a rookie's points a game so far. Reads no result of a class after 2023
       python3 -W ignore score.py LOCKED RIVALS RESULTS.csv [OTHER.csv]      the counts. RESULTS: model,class,pos,name,pick,result (a man drafted and never used: 0; classes that aren't over aren't in it). OTHER: model,class,pos,name,score (guide A's, or any order), private
       python3 -W ignore score.py --selftest"""
import csv, hashlib, json, os, sys, unicodedata
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; POS = ("QB", "RB", "WR", "TE"); MARKS = {"QB": range(16, 27, 2), "RB": range(10, 21, 2), "WR": range(10, 21, 2), "TE": range(8, 19, 2)}; M6 = [f"mark{j}" for j in range(1, 7)]; S6 = [f"slot{j}" for j in range(1, 7)]
FLOOR, DRAWS, SEED, WHOLE = .5, 4000, 11, {"prospects": 3, "rookies": 2}      # odds read between 0.5% and 99.5% (the pages round down, so "0%" means under 1%); draws of the range; classes before anybody says "better"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest(); key = lambda s: "".join(c for c in unicodedata.normalize("NFKD", str(s).lower()) if c.isalnum())


def share(score, real, n=None):
    """(points right, points at stake) over the pairs of one class and position, as rookies_v2/nextup.py counts them: a pair counts by the points between the two, a tie is half right. n: how often each man was drawn"""
    a, b = np.triu_indices(len(real), 1); w = np.abs(real[a] - real[b]); w = w if n is None else w * n[a] * n[b]; return float((w * (.5 + .5 * np.sign(score[a] - score[b]) * np.sign(real[a] - real[b]))).sum()), float(w.sum())


def order(T, ours, his):
    """ours and his, in 100, over every class and position in T; the gap's 95% range by drawing men again inside each class and position; our lead class by class"""
    G = [(c, q[ours].values.astype(float), q[his].values.astype(float), q.result.values.astype(float)) for (c, _), q in T.groupby(["class", "pos"], sort=True) if len(q) > 1]; g = np.random.default_rng(SEED)
    def gap(ns): A, B = ([share(x[i], x[3], n) for x, n in zip(G, ns)] for i in (1, 2)); s = sum(b for _, b in A); return 100 * sum(a for a, _ in A) / s, 100 * sum(a for a, _ in B) / s
    o, h = gap([None] * len(G)); D = [np.subtract(*gap([np.bincount(g.integers(0, len(x[3]), len(x[3])), minlength=len(x[3])) for x in G])) for _ in range(DRAWS)]; by = {}
    for c, x, y, r in G: a, b = share(x, r), share(y, r); q = by.setdefault(c, [0, 0, 0]); q[0] += a[0]; q[1] += b[0]; q[2] += a[1]
    return dict(ours=o, his=h, lo=float(np.quantile(D, .025)), hi=float(np.quantile(D, .975)), by={c: 100 * (a - b) / s for c, (a, b, s) in by.items()}, n=len(T))


def loss(T, cols): p = np.clip(T[cols].values.astype(float), FLOOR, 100 - FLOOR) / 100; y = np.array([[r >= m - 1e-9 for m in MARKS[q]] for r, q in zip(T.result.astype(float), T.pos)]); return -np.where(y, np.log(p), np.log(1 - p)).mean(1)


def book(locked, rivals, results, other=None):
    L = pd.read_csv(locked); R = pd.read_csv(rivals); Z = pd.read_csv(results); K = ["model", "class", "pos", "name"]; T = L.merge(R.drop(columns="pick"), on=K, how="left", validate="1:1"); assert T.slot1.notna().all(), "a locked man without his slot's odds"
    T["nk"], Z["nk"] = T.name.map(key), Z.name.map(key); real = T.pick_is == "real"; J = ["model", "class", "pos"]; a = T[real].merge(Z[[*J, "pick", "result"]], on=[*J, "pick"], how="left"); b = T[~real].merge(Z[[*J, "nk", "result"]], on=[*J, "nk"], how="left"); T = pd.concat([a, b], ignore_index=True)
    over = {tuple(x) for x in Z[["model", "class"]].drop_duplicates().values}; T = T[[(m, c) in over for m, c in zip(T.model, T["class"])]]; gone = T[T.result.isna()]; bad = gone[gone.pick_is == "real"]; assert not len(bad), f"no result for {list(bad.name[:5])}: a drafted man who never played is 0, not blank"
    if other: O = pd.read_csv(other); O["nk"] = O.name.map(key); T = T.merge(O[[*J, "nk", "score"]], on=[*J, "nk"], how="left", validate="m:1")
    T = T[T.result.notna()].reset_index(drop=True); top = T.groupby(J)[["adp_one_qb", "adp_superflex"]].transform("max")      # no ADP: behind everybody who has one, level with the others who have none
    T["ours"] = T.points * 1e6 + T[[f"mark{j}" for j in (3, 2, 1)]].sum(axis=1) * 1e2 - T.pick; T["slot"] = -T.pick.astype(float); T["adp"] = -T.adp_one_qb.fillna(top.adp_one_qb + 1).fillna(0.0); T["adp_sf"] = -T.adp_superflex.fillna(top.adp_superflex + 1).fillna(0.0); return T, gone


def told(T, gone):
    out = []; say = out.append; verdict = lambda r, c, n: f"only {c} of {n} classes are over: no verdict" if c < n else "ahead, shown" if r["lo"] > 0 else "behind, shown" if r["hi"] < 0 else "level: could be luck"
    for m, t in T.groupby("model"):
        cs = sorted(t["class"].unique()); say(f"{m}, classes {', '.join(map(str, cs))}: {len(t)} men. Locked men never drafted and left out: {int((gone.model == m).sum())}")
        riv = [("NFL draft order (the headline)", "slot", t), ("rookie-draft ADP, one-quarterback", "adp", t[t["class"].isin([c for c in cs if t[t["class"] == c].adp_one_qb.notna().any()])]), ("rookie-draft ADP, superflex (printed, no verdict)", "adp_sf", t[t["class"].isin([c for c in cs if t[t["class"] == c].adp_superflex.notna().any()])])]
        if m == "rookies": riv.insert(1, ("his points a game when locked (0 if he hadn't played)", "ppg", t.assign(ppg=t.ppg.fillna(0.0))))
        if "score" in t: riv.append(("the other list, on the men both rate", "score", t[t.score.notna()]))
        for nm, k, q in riv:
            if not len(q): say(f"  order v {nm}: no class has one"); continue
            r = order(q, "ours", k); c = q["class"].nunique(); say(f"  order v {nm}: ours {r['ours']:.1f}, theirs {r['his']:.1f}, {r['ours'] - r['his']:+.1f} [95% {r['lo']:+.1f}, {r['hi']:+.1f}], {r['n']} men; by class " + ", ".join(f"{a} {b:+.1f}" for a, b in sorted(r["by"].items())) + ("" if "no verdict" in nm else f" -> {verdict(r, c, WHOLE[m])}"))
        d = loss(t, M6) - loss(t, S6); g = np.random.default_rng(SEED); e = [d[g.integers(0, len(d), len(d))].mean() for _ in range(DRAWS)]; say(f"  odds, log loss over the six marks: ours {loss(t, M6).mean():.4f}, the slot alone {loss(t, S6).mean():.4f}, {d.mean():+.4f} [95% {np.quantile(e, .025):+.4f}, {np.quantile(e, .975):+.4f}] (lower is better)")
        say(f"  points: off by {(t.points - t.result).abs().mean():.2f} on everybody" + (f"; for the {int((t.result > 0).sum())} who had a season, 'if he plays' is off by {(t.points_if_he_plays - t.result)[t.result > 0].abs().mean():.2f}" if m == "prospects" else ""))
    return out


def rivals(site, day):
    """odds from the draft slot alone, one logistic fit a position and mark on the log of the pick, on the men and results ours was fit on (Prospects: classes 2011-2023; Rookies: 2011-2022)"""
    from sklearn.linear_model import LogisticRegression
    sys.path[:0] = [os.path.join(BT, d) for d in ("b2s_forms", "rookies_v2", "prospects_v3")]; import live_on_b2s as LB, grade as G; from nextup import future
    L = pd.read_csv(os.path.join(HERE, sorted(f for f in os.listdir(HERE) if f.startswith("locked_") and f.endswith(".csv"))[-1])); J = json.load(open(os.path.join(site, "data", "rookies-beta.json"))); out = []
    pg = {(r[1], p, r[0]): r[d["fields"].index("pg")] for p, d in J["pos"].items() for r in d["rows"]}
    for p in POS:
        D = LB.frame(p)[0]; D = D[D.yr.between(2011, 2023)]; R, _ = G.load(p); R = R.merge(D[["yr", "pick"]], on=["yr", "pick"]); know = future(p, R)[1]; ok = ~np.isnan(know)
        for m, pick, y in (("prospects", D.pick.values, D.best_two.values), ("rookies", R.pick.values[ok], know[ok])):
            q = L[(L.model == m) & (L.pos == p)]; x, z = np.log(pick.astype(float))[:, None], np.log(q.pick.values.astype(float))[:, None]; top = np.ones(len(q)); o = []
            for k in MARKS[p]: h = y >= k - 1e-9; v = LogisticRegression().fit(x, h).predict_proba(z)[:, 1] if h.any() else np.zeros(len(q)); top = np.minimum(top, v); o.append(top)
            for i, r in enumerate(q.itertuples()): out.append([m, r[2], p, r.name, r.pick] + [f"{100 * v[i]:.2f}" for v in o] + [("" if pg.get((r[2], p, r.name)) is None else pg[(r[2], p, r.name)]) if m == "rookies" else ""])
            print(f"{m} {p}: {len(y)} men learned from, {int((y >= list(MARKS[p])[2]).sum())} at {list(MARKS[p])[2]}+, {len(q)} locked")
    f = f"rivals_{day}.csv"; path = os.path.join(HERE, f); assert not os.path.exists(path), f"{f} is locked already"; assert len(out) == len(L)
    with open(path, "w", newline="") as h: w = csv.writer(h); w.writerow(["model", "class", "pos", "name", "pick", *S6, "ppg"]); w.writerows(out)
    with open(os.path.join(HERE, "locked.sha256"), "a") as h: h.write(f"{sha(path)}  {f}\n")
    print(f, len(out), "lines")


def selftest():
    import tempfile; L = os.path.join(HERE, "locked_2026-12-31.csv"); V = os.path.join(HERE, sorted(f for f in os.listdir(HERE) if f.startswith("rivals_"))[-1]); T = pd.read_csv(L); g = np.random.default_rng(3); bad = 0
    def ok(nm, c, x=""): nonlocal bad; bad += not c; print(("ok   " if c else "FAIL ") + nm + ("" if c else f" :: {x}"))
    def run(result, classes=(2025, 2026, 2027), other=None):
        with tempfile.TemporaryDirectory() as t:
            z = T.assign(result=result)[["model", "class", "pos", "name", "pick", "result"]]; z[z["class"].isin(classes)].dropna().to_csv(f"{t}/r.csv", index=False)
            if other is not None: other.to_csv(f"{t}/o.csv", index=False)
            return book(L, V, f"{t}/r.csv", f"{t}/o.csv" if other is not None else None)
    dealt = pd.Series(g.gamma(1.2, 5, len(T))); mine = T.points + g.normal(0, .5, len(T)); slot = 20 - 3 * np.log(T.pick) + g.normal(0, .5, len(T)); a, b, c = (told(*run(x.clip(lower=0))) for x in (mine, slot, dealt)); head = lambda o, i=0: [l for l in o if "headline" in l][i]
    ok("results that follow our points: ahead of the draft, shown", "-> ahead, shown" in head(a), head(a)); ok("results that follow the pick: behind it, shown", "-> behind, shown" in head(b), head(b)); ok("results dealt at random: level", "-> level" in head(c), head(c))
    ok("the odds follow: better than the slot's when the results are ours", "-0." in next(l for l in a if "log loss" in l), a); one = told(*run(mine.clip(lower=0), (2025,))); ok("one class over: no verdict, whatever it says", "only 1 of 3 classes" in head(one) and "shown" not in " ".join(one), head(one))
    q, _ = run(mine.clip(lower=0)); ok("an odds of 0 that comes in costs a lot and isn't infinite", np.isfinite(loss(q.assign(result=99.0), M6)).all() and (q[M6] == 0).any().any()); ok("no ADP: last, level with the others who have none", all(x[x.adp_one_qb.isna()].adp.nunique() <= 1 and (not x.adp_one_qb.notna().any() or not x.adp_one_qb.isna().any() or x[x.adp_one_qb.isna()].adp.max() < x[x.adp_one_qb.notna()].adp.min()) for _, x in q.groupby(["model", "class", "pos"])))
    ok("the page's own order: points, then the odds, then the pick", all((x.sort_values("ours", ascending=False).points.diff().dropna() <= 1e-9).all() for _, x in q.groupby(["model", "class", "pos"])))
    hole = mine.clip(lower=0).astype(float); i = T.index[(T["class"] == 2025)][0]; hole[i] = np.nan
    try: run(hole); ok("a drafted man without a result stops it", False)
    except AssertionError as e: ok("a drafted man without a result stops it", "is 0, not blank" in str(e))
    late = mine.clip(lower=0).astype(float); late[T.index[T["class"] == 2027][:4]] = np.nan; _, gone = run(late); ok("a 2027 man nobody drafted is left out and counted", len(gone) == 4, len(gone))
    O = T[T["class"] <= 2026].sample(frac=.6, random_state=1)[["model", "class", "pos", "name"]].assign(score=lambda d: g.normal(size=len(d))); o = told(*run(mine.clip(lower=0), other=O)); ok("another list is read on the men both rate", any("the other list" in l and f"{len(O[O.model == 'prospects'])} men" in l for l in o), [l for l in o if "other" in l])
    sys.path[:0] = [os.path.join(BT, d) for d in ("b2s_forms", "rookies_v2", "prospects_v3")]; from nextup import pairs; x = q[(q.model == "prospects") & (q.pos == "WR")]; A = pairs(x.ours.values, x.result.values, x["class"].values, np.ones(len(x), bool)); B = {k: share(z.ours.values, z.result.values) for k, z in x.groupby("class")}; ok("the pairs are counted as rookies_v2/nextup.py counts them", all(np.allclose(A[k], B[k]) for k in A), (A, B))
    print(f"{bad} failed"); sys.exit(bad > 0)


if __name__ == "__main__":
    if ARGS[:1] == ["--rivals"] and len(ARGS) == 3: rivals(*ARGS[1:])
    elif ARGS == ["--selftest"]: selftest()
    elif len(ARGS) in (3, 4) and not ARGS[0].startswith("-"): print("\n".join(told(*book(*ARGS))))
    else: sys.exit(__doc__)
