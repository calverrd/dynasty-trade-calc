#!/usr/bin/env python3
"""The challenge's counts, written before any result (PLAN.md, "The counts, whole"). Every choice is made here, so nobody makes one in 2028.
usage: python3 -W ignore score.py RESULTS.csv [OTHER.csv]   the counts, on every file in locked.sha256 (it stops when one was touched). RESULTS: model,class,pos,name,pick,result,through: every drafted man of a class that is over, 0 for one who never had a season; through: the last NFL season in the result. OTHER: guide A's own file (ver,yr,pos,name,score), private, one of OTHERS below
       python3 -W ignore score.py --rivals SITE DATE        rivals_DATE.csv: each locked man's odds from his draft slot alone, and a rookie's points a game so far. Reads no result of a class after 2023
       python3 -W ignore score.py --plain SITE DATE         plain_DATE.csv: a locked rookie's odds from two numbers, his draft slot and his points a game so far. Reads no result of a class after 2022
       python3 -W ignore score.py --selftest"""
import csv, datetime, hashlib, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; sys.path.insert(0, HERE); import lock; key = lock.key
POS = ("QB", "RB", "WR", "TE"); MARKS = {"QB": range(16, 27, 2), "RB": range(10, 21, 2), "WR": range(10, 21, 2), "TE": range(8, 19, 2)}; M6, S6, P6 = ([f"{w}{j}" for j in range(1, 7)] for w in ("mark", "slot", "plain"))
FLOOR, DRAWS, SEED, WHOLE = .5, 4000, 11, {"prospects": 3, "rookies": 2}      # N327: odds read between 0.5% and 99.5% (the pages round down, so "0%" means under 1%); draws of the range; classes before anybody says "better"
OTHERS = {"c77241d0b18cd692"}      # sha256 (first 16) of the lists guide A's side may be read from: its scores for the classes of 2025 and 2026, as they stood on Dec 31 2026. A later list is added here before its class has played a game
J = ["model", "class", "pos"]; LAST = {"prospects": 2, "rookies": 3}      # seasons after his draft year that the result runs to (Years 1-3, Years 2-4)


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


def files(here=HERE):
    """the locked men, each class from the first file that holds it on its real picks; the class of 2027 as December expected it stays beside that, under its own word. With them: the slot's odds, a rookie's points and two-number odds, the ADP"""
    F = lock.listed(here); read = lambda w: [pd.read_csv(os.path.join(here, f)) for f in F if f.startswith(w + "_")]; out, seen = [], set()
    for L in read("locked"):
        for (m, c, w), q in L.groupby(["model", "class", "pick_is"]):
            if (m, c, w) not in seen: seen.add((m, c, w)); out.append(q)
    L = pd.concat(out, ignore_index=True); K = [*J, "name"]
    def add(L, D, cols): D = D[[*K, "pick", *cols]].drop_duplicates([*K, "pick"]); return L.merge(D, on=[*K, "pick"], how="left", validate="m:1")
    L = add(L, pd.concat(read("rivals")), [*S6, "ppg"]); L = add(L, pd.concat(read("plain")), P6); rook = L.model == "rookies"
    assert L.slot1.notna().all(), f"no slot odds for {list(L[L.slot1.isna()].name[:5])}: run --rivals after every lock"; assert L[rook].plain1.notna().all(), "a locked rookie without his two-number odds: run --plain"
    for A in read("adp"):
        two = set(A["class"]) & set(L[L.adp_one_qb.notna() | L.adp_superflex.notna()]["class"]); assert not two, f"a second ADP for {two}: a class has one, the first that was locked"
        L = L.merge(A[["class", "pos", "name", "adp_one_qb", "adp_superflex"]], on=["class", "pos", "name"], how="left", suffixes=("", "_x"), validate="m:1")
        for c in ("adp_one_qb", "adp_superflex"): L[c] = L[c].fillna(L.pop(c + "_x"))
    return L


def results(path, today=None):
    Z = pd.read_csv(path); assert list(Z.columns[:7]) == [*J, "name", "pick", "result", "through"], "RESULTS: model,class,pos,name,pick,result,through"; Z["nk"] = Z.name.map(key); b = Z[~Z.result.between(0, 40)]; today = today or datetime.date.today()
    for m, c, s in Z[["model", "class", "through"]].drop_duplicates().itertuples(index=False): want = c + LAST[m]; assert s == want, f"{m} {c} is scored on results through the season of {want}, and RESULTS says {s}"; assert today >= datetime.date(want + 1, 1, 12), f"the season of {want} isn't over on {today}: {m} {c} can't be scored"
    for c, q in Z.groupby("class"):
        w = q.pivot_table(index=["pos", "pick"], columns="model", values="result", aggfunc="first").dropna()
        assert w.shape[1] < 2 or (w.prospects > 0).sum() < 5 or not np.allclose(w.prospects, w.rookies), f"class {c}: Rookies' results are Prospects' to the last man. Prospects counts Years 1 to 3, Rookies Years 2 to 4"
    assert not len(b), f"a result that is blank or isn't points a game: {list(b.name[:5])} (a drafted man who never had a season is 0)"
    for by in ([*J, "nk"], ["model", "class", "pick"]): d = Z[Z.duplicated(by, keep=False)]; assert not len(d), f"twice in RESULTS: {sorted(set(d.name))[:5]}"
    return Z


def book(path, other=None, here=HERE, known=OTHERS, today=None):
    """(the men to count, the men of the December list nobody drafted). Anybody who can't be placed stops it"""
    L = files(here); Z = results(path, today); off = lock.left_out(here); z = np.array([(c, p, n) in off for c, p, n in zip(Z["class"], Z.pos, Z.nk)], bool); Z = Z[~z]; z.any() and print(f"drafted, never on the page, so counted for nobody (names.csv): {', '.join(sorted(set(results(path, today).name[z])))}"); same, apart = (lock.looked_up(w, here) for w in ("same", "two")); over = {tuple(x) for x in Z[["model", "class"]].drop_duplicates().values}; L = L[[(m, c) in over for m, c in zip(L.model, L["class"])]].copy(); L["nk"] = L.name.map(key); real = L.pick_is == "real"
    for m, c in sorted(over): assert ((L.model == m) & (L["class"] == c) & real).any(), f"{m} {c} has results and no lock on its real picks: nothing can be said of a class from its December list alone"
    a = L[real].merge(Z[[*J, "pick", "nk", "result"]].rename(columns={"nk": "zk"}), on=[*J, "pick"], how="left"); b = a[a.result.isna()]; assert not len(b), f"drafted and not in RESULTS: {list(b.name[:5])}"
    b = a[np.array([x != y and (c, x, y) not in same for c, x, y in zip(a["class"], a.nk, a.zk)], bool)]; assert not len(b), f"another name at that pick: {[(x.name, x.zk) for x in b.itertuples(index=False)][:5]}"; b = len(Z) - len(a); assert b == 0, f"{b} men in RESULTS who were never locked"
    e = L[~real].copy(); z = Z[["model", "class", "nk", "pos"]].drop_duplicates(["model", "class", "nk"]).set_index(["model", "class", "nk"]).pos.to_dict(); e["nk"] = [n if (m, c, n) in z else next((o for (k, x, o) in sorted(same) if k == c and x == n and (m, c, o) in z), n) for m, c, n in zip(e.model, e["class"], e.nk)]
    at2 = e[np.array([((m, c, n) in z and z[m, c, n] != p and (c, n, n) not in apart and any(k == c and x == n for k, x, _ in same)) for m, c, n, p in zip(e.model, e["class"], e.nk, e.pos)], bool)]; e = e.drop(at2.index); [print(f"drafted at another position, left out of December's list: {n}") for n in at2.name]      # names.csv says he is the same man: a pair is made inside one position, so he has none there
    e = e.merge(Z[[*J, "nk", "result"]], on=[*J, "nk"], how="left"); gone = e[e.result.isna()]; free = Z[~Z.nk.isin(set(e.nk))]
    near = [(g.name, z.name) for g in gone.itertuples(index=False) for z in Z[(Z.model == g.model) & (Z["class"] == g[1])].itertuples(index=False) if z.nk == g.nk or (z.nk in set(free.nk) and key(z.name.split()[-1]) == key(g.name.split()[-1])) if (g[1], g.nk, z.nk) not in apart]
    assert not near, f"December's list and RESULTS may mean the same man, by another spelling or position: {near[:5]}. Look him up and say so in names.csv (is: same, or two)"
    T = pd.concat([a.drop(columns="zk"), e[e.result.notna()]], ignore_index=True)
    if other:
        assert lock.sha(other)[:16] in known, "that list isn't one named before the class played (OTHERS)"; O = pd.read_csv(other); O = O[O.ver == O.yr].rename(columns={"yr": "class"}).assign(model="prospects", nk=lambda d: d.name.map(key)); q = O[O["class"].isin(T["class"])]
        T = T.merge(O[[*J, "nk", "score"]], on=[*J, "nk"], how="left", validate="m:1"); w = T[T.score.notna()]; r = [x.score.corr(-x.pick, method="spearman") for _, x in w.groupby(["class", "pos"]) if len(x) > 4]; assert np.mean(r) > 0, "the other list's best men have its lowest numbers: it holds ranks, not scores"
        t = {(a, b, c) for a, b, c in zip(w["class"], w.pos, w.nk)}; print("in the other list and not among the locked: " + (", ".join(n for n, c, p, k in zip(q.name, q["class"], q.pos, q.nk) if (c, p, k) not in t) or "nobody"))
    T = T.reset_index(drop=True); G = [*J, "pick_is"]; top = T.groupby(G)[["adp_one_qb", "adp_superflex"]].transform("max"); T["adp"] = -T.adp_one_qb.fillna(top.adp_one_qb + 1).fillna(0.0); T["adp_sf"] = -T.adp_superflex.fillna(top.adp_superflex + 1).fillna(0.0)      # no ADP: behind everybody who has one, level with the others who have none
    at = np.lexsort([T.pick, -T.mark1, -T.mark2, -T.mark3, -T.points]); T["ours"] = 0.0; T.loc[at, "ours"] = -np.arange(len(T), dtype=float); T["slot"] = -T.pick.astype(float); T["ppg0"] = T.ppg.fillna(0.0); T["two"] = T[P6].sum(axis=1); return T, gone


def told(T, gone):
    out = []; say = out.append; verdict = lambda r, c, n: f"only {c} of {n} classes: no verdict" if c < n else "ahead, shown" if r["lo"] > 0 else "behind, shown" if r["hi"] < 0 else "level: could be luck"
    def line(nm, q, k, n):
        if not len(q): say(f"  order v {nm}: no class has one"); return
        r = order(q, "ours", k); c = q["class"].nunique(); say(f"  order v {nm}: ours {r['ours']:.1f}, theirs {r['his']:.1f}, {r['ours'] - r['his']:+.1f} [95% {r['lo']:+.1f}, {r['hi']:+.1f}], {r['n']} men; by class " + ", ".join(f"{a} {b:+.1f}" for a, b in sorted(r["by"].items())) + (f" -> {verdict(r, c, n)}" if n else ""))
    has = lambda t, c: t[t["class"].isin(t[t[c].notna()]["class"].unique())]
    for m, A in T.groupby("model"):
        t = A[A.pick_is == "real"]; n = WHOLE[m]; cs = sorted(t["class"].unique()); say(f"{m}, classes {', '.join(map(str, cs))}, real picks: {len(t)} men")
        if m == "rookies": line("his draft slot and points a game together (the headline)", t, "two", n); line("his points a game when locked (0 if he hadn't played)", t, "ppg0", n)
        line("NFL draft order" + (" (the headline)" if m == "prospects" else ""), t, "slot", n); line("rookie-draft ADP, one-quarterback", has(t, "adp_one_qb"), "adp", n); line("rookie-draft ADP, superflex (printed, no verdict)", has(t, "adp_superflex"), "adp_sf", 0)
        if "score" in t and m == "prospects": line("the other list, on the men both rate", t[t.score.notna()], "score", n)
        for nm, cols in ([("his slot and points a game", P6)] if m == "rookies" else []) + [("the slot alone", S6)]:
            d = loss(t, M6) - loss(t, cols); g = np.random.default_rng(SEED); e = [d[g.integers(0, len(d), len(d))].mean() for _ in range(DRAWS)]; say(f"  odds, log loss over the six marks: ours {loss(t, M6).mean():.4f}, {nm} {loss(t, cols).mean():.4f}, {d.mean():+.4f} [95% {np.quantile(e, .025):+.4f}, {np.quantile(e, .975):+.4f}] (lower is better)")
        say(f"  points: off by {(t.points - t.result).abs().mean():.2f} on everybody" + (f"; for the {int((t.result > 0).sum())} who had a season, 'if he plays' is off by {(t.points_if_he_plays - t.result)[t.result > 0].abs().mean():.2f}" if m == "prospects" else ""))
        for c, d in A[A.pick_is == "expected"].groupby("class"): say(f"{m}, class {c} as December expected it: {len(d)} men, {int(((gone.model == m) & (gone['class'] == c)).sum())} never drafted and left out"); line("December's own expected picks (no verdict)", d, "slot", 0)
    return out


def learn(p, last=2023, held=()):
    """the men and results ours was fit on: Prospects 2011 to last without the held classes, Rookies 2011-2022"""
    sys.path[:0] = [os.path.join(BT, d) for d in ("b2s_forms", "rookies_v2", "prospects_v3")]; import live_on_b2s as LB, grade as G; from nextup import future
    D = LB.frame(p)[0]; D = D[D.yr.between(2011, last) & ~D.yr.isin(list(held))]; blank = D[D.best_two.isna()]; assert not len(blank) and (D[D.yr == D.yr.max()].best_two > 0).sum() > 1, f"{p}: the page has learned from classes up to {last}, and the results of {sorted(set(blank.yr)) or D.yr.max()} aren't in the builders' files; a blank would count as a miss at every mark"; R, _ = G.load(p); R = R.merge(D[["yr", "pick"]], on=["yr", "pick"]); know = future(p, R)[1]; ok = ~np.isnan(know); return D, R[ok], know[ok]


def ladder(X, y, Z, p):
    """six odds, one logistic fit a mark with scikit-learn's own default pull towards zero (C = 1), never rising with the mark"""
    from sklearn.linear_model import LogisticRegression
    top, o = np.ones(len(Z)), []
    for k in MARKS[p]: h = y >= k - 1e-9; v = LogisticRegression().fit(X, h).predict_proba(Z)[:, 1] if h.any() else np.zeros(len(Z)); top = np.minimum(top, v); o.append(top)
    return o


def so_far(site): J = json.load(open(os.path.join(site, "data", "rookies-beta.json"))); return {(p, r[d["fields"].index("n")], r[1]): r[d["fields"].index("pg")] for p, d in J["pos"].items() for r in d["rows"]}, {(p, r[1], r[2]): r[d["fields"].index("pg")] or 0.0 for p, d in J["pos"].items() for r in d["rows"]}


def unlocked(what):
    """the locked men who have no line in a rivals_ or plain_ file yet"""
    F = lock.listed(); K = [*J, "name", "pick"]; L = pd.concat([pd.read_csv(os.path.join(HERE, f)) for f in F if f.startswith("locked_")]).drop_duplicates(K); had = [pd.read_csv(os.path.join(HERE, f)) for f in F if f.startswith(what + "_")]
    return L if not had else L[~L.set_index(K).index.isin(pd.concat(had).set_index(K).index)]


def rivals(site, day):
    pg, _ = so_far(site); out = []; L = unlocked("rivals"); assert len(L), "every locked man has his slot's odds"; page = json.load(open(os.path.join(site, "data", "prospects-beta.json")))      # done, held: the classes the page's own fit has learned from, so the slot has as many as ours (Fable: they were typed in, and draft night's fit has 2024 in it)
    for p in POS:
        D, R, know = learn(p, page["done"], page["held"])
        for m, pick, y in (("prospects", D.pick.values, D.best_two.values), ("rookies", R.pick.values, know)):
            q = L[(L.model == m) & (L.pos == p)]
            if not len(q): continue
            o = ladder(np.log(pick.astype(float))[:, None], y, np.log(q.pick.values.astype(float))[:, None], p)
            for i, r in enumerate(q.itertuples()): g = pg.get((p, r.name, r[2])); out.append([m, r[2], p, r.name, r.pick] + [f"{100 * v[i]:.2f}" for v in o] + ["" if m == "prospects" or g is None else g])
            print(f"{m} {p}: {len(y)} men learned from, {len(q)} locked")
    lock.put(f"rivals_{day}.csv", [*J, "name", "pick", *S6, "ppg"], out); print(len(out), "lines")


def plain(site, day):
    """Fable, Jan 1 2027: the draft slot hasn't seen his rookie year and ours has, so against it ours can hardly lose. The fair rival knows both things anybody can look up: where he was picked and what he has scored a game"""
    _, pg = so_far(site); V = pd.concat([pd.read_csv(os.path.join(HERE, f)) for f in lock.listed() if f.startswith("rivals_")]); out = []; L = unlocked("plain"); L = L[L.model == "rookies"].merge(V[[*J, "name", "pick", "ppg"]], on=[*J, "name", "pick"], validate="1:1"); assert len(L), "every locked rookie has his two-number odds"
    for p in POS:
        _, R, know = learn(p); q = L[L.pos == p]; had = np.array([pg[p, a, b] for a, b in zip(R.yr, R.pick)]); X = np.c_[np.log(R.pick.values.astype(float)), had]; o = ladder(X, know, np.c_[np.log(q.pick.values.astype(float)), q.ppg.fillna(0.0).values], p)
        for i, r in enumerate(q.itertuples()): out.append(["rookies", r[2], p, r.name, r.pick] + [f"{100 * v[i]:.2f}" for v in o])
        print(f"{p}: {len(know)} men learned from, {len(q)} locked")
    lock.put(f"plain_{day}.csv", [*J, "name", "pick", *P6], out); print(len(out), "lines")


if __name__ == "__main__":
    if ARGS[:1] in (["--rivals"], ["--plain"]) and len(ARGS) == 3: (rivals if ARGS[0] == "--rivals" else plain)(*ARGS[1:])
    elif ARGS == ["--selftest"]: import selftest; selftest.main()
    elif len(ARGS) in (1, 2) and not ARGS[0].startswith("-"):
        T = book(*ARGS); print("read: " + "; ".join(f"{os.path.basename(f)} {lock.sha(f)[:16]}" for f in [*ARGS, *(os.path.join(HERE, x) for x in lock.listed()), *([os.path.join(HERE, "names.csv")] if os.path.exists(os.path.join(HERE, "names.csv")) else [])])); print("\n".join(told(*T)))
    else: sys.exit(__doc__)
