"""python3 lab.py [check]  ->  run.txt. PLAN.md, filed with this file. Needs fetch.sh's files in RAW/raw and db_playerids.csv (DynastyProcess, public). look() is expert_ranks/lab.py's, with a price for the rank"""
import json, os, sys; CHECK = "check" in sys.argv; sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.join(HERE, "..", "rookies_v2"); sys.path[:0] = [R2]
import numpy as np, pandas as pd
import forms as F
from nextup import against, future, pairs
from sklearn.linear_model import LogisticRegression
RAW = os.path.expanduser("~/proj_lab/year2_price/raw"); IDS = os.path.expanduser("~/dec22_raw/db_playerids.csv")
FIRST, LAST = 2011, 2022      # the floor; the newest class with a finished Year 4
DEALS, A = 200, .025          # hand-set: 200 deals as expert_ranks (N257); 95% range, one look
NEED = 8                      # hand-set: better in 8 of 12 classes, the bar of rookies_v2 Amendment 11
CUT = .05                     # the site's own cutoff: it doesn't list a man taken in under 5% of drafts
L = []; POS = list(F.SPEC); MARKS = {p: S["rungs"] for p, S in F.SPEC.items()}
FULL = 10                     # hand-set, before any score: "in every draft" is the share of the 10th most-drafted man (the site counts one man twice in 2018, so not the first)
def say(s=""): print(s, flush=True); L.append(s)


I = pd.read_csv(IDS, low_memory=False); I = I[I.mfl_id.notna() & (I.draft_year.isna() | I.draft_year.le(LAST))].assign(id=lambda d: d.mfl_id.astype(float).astype(int)).drop_duplicates("id"); WHO = I.set_index("id")[["name", "position", "draft_year"]]      # classes after LAST go here, before anything is joined
D = I[I.draft_ovr.notna() & I.draft_year.ge(FIRST)].sort_values("position", key=lambda s: ~s.isin(POS), kind="stable"); assert not D[D.position.isin(POS)].duplicated(["draft_year", "draft_ovr"]).any(); D = D.drop_duplicates(["draft_year", "draft_ovr"]); IDOF = D.set_index(["draft_year", "draft_ovr"]).id.to_dict()


def read(y, kind, period):
    a = json.load(open(os.path.join(RAW, f"{y}_{kind}_{period}.json"))); assert "adp" in a and int(a["adp"]["totalDrafts"]) > 0, (y, kind, period, "no drafts in the file"); d = pd.DataFrame(a["adp"]["player"]).astype({"averagePick": float, "draftsSelectedIn": float}); d["id"] = d.id.astype(int); return int(a["adp"]["totalDrafts"]), d.set_index("id")[["averagePick", "draftsSelectedIn"]]


def clean(all_, late, y):
    """the drafts in `all_` that aren't in `late`, player by player; the season's own rookies out (rookie-only drafts are mixed in, and lift them). price: his average pick, a draft that left him out counting as the deepest price on the list"""
    (n, a), (s, b) = all_, late; b = b.reindex(a.index).fillna(0); m = a.draftsSelectedIn - b.draftsSelectedIn; d = pd.DataFrame({"m": m, "avg": (a.averagePick * a.draftsSelectedIn - b.averagePick * b.draftsSelectedIn) / m.where(m > 0)}).join(WHO, how="inner"); d = d[~(d.draft_year >= y)]; d["share"] = d.m / (n - s); top = d.share.nlargest(FULL).min(); d = d[d.share >= CUT]; d["share"] = (d.share / top).clip(0, 1); d["price"] = d.share * d.avg + (1 - d.share) * d.avg.max(); assert d.avg.min() >= 1 and top < 1.02, (y, top); return n - s, d


OURS = {}      # {id: position}: the id file has a man's latest position (Ty Montgomery a back, Rondale Moore 'XX'); our own rookies keep the one we have them at


def listed(T, kind="N", late="START"):
    """each man's log place at his position by his Year 2 price; not on the list = one place under the last man"""
    o, seen, used = np.zeros(len(T)), np.zeros(len(T), bool), {}
    for c in sorted(T.yr.unique()):
        n, d = clean(read(c + 1, kind, "ALL"), read(c + 1, kind, late), c + 1); used[int(c)] = n; d.position = [OURS.get(i, p) for i, p in zip(d.index, d.position)]
        for i in np.where(T.yr == c)[0]: v = d.price.get(IDOF.get((float(c), float(T.pick.values[i])))); g = d[d.position == T.pos.values[i]].price.values; seen[i] = v is not None; o[i] = np.log(1 + ((g < v).sum() if seen[i] else len(g)))
    return o, seen, used


def look(name, T, P, v, lr, seen, used, rule):
    n = len(T); yr, pos = T.yr.values, T.pos.values; cell = np.array([f"{a}{b}" for a, b in zip(yr, pos)]); M = np.array([MARKS[p] for p in pos], float); Y = (v[:, None] >= M - 1e-9) * 1; step = np.column_stack([M[:, 0], np.diff(M, axis=1)]); six = lambda q: (q * step).sum(1); ours = six(P); every = np.ones(n, bool); lg = F.lgt(P); mine = np.log(pd.Series(-ours).groupby(cell).rank(method="first").values); assert not np.isnan(v).any() and not np.isnan(P).any()
    def fit(x):
        out = np.zeros_like(P)
        for c in np.unique(yr):
            a, q = yr != c, yr == c; Z = []
            for u in [mine] + ([x] if x is not None else []):
                z = np.zeros(n); Z.append(z)
                for p in POS: z[pos == p] = u[pos == p] - u[a & (pos == p)].mean()
            X = lambda m: np.column_stack([lg[m].ravel()] + [np.repeat(z[m], 6) for z in Z]); out[q] = np.minimum.accumulate(LogisticRegression(C=1e6, max_iter=2000).fit(X(a), Y[a].ravel()).predict_proba(X(q))[:, 1].reshape(-1, 6), 1)
        return out
    place = lambda s: pd.Series(s).groupby(cell).rank(pct=True).values; order = lambda s: [pairs(s[pos == p], v[pos == p], yr[pos == p], every[pos == p]) for p in POS]; e = lambda p: F.ll(Y, p).mean(1)
    base = e(fit(None)); new = fit(lr); d = e(new) - base; lo, hi = F.boot(d, cell, A); by = {int(c): d[yr == c].mean() for c in np.unique(yr)}
    if rule == "quick": return d.mean(), hi, sum(z < 0 for z in by.values())
    say(f"\n######## {name}: {n} drafted, classes {yr.min()}-{yr.max()}, {seen.mean():.0%} on the list; drafts counted {min(used.values())}-{max(used.values())} a season")
    say(f"  error: ours as it stands {e(P).mean():.4f}, ours again {base.mean():.4f}, with price {(base + d).mean():.4f}: {d.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}]; lower in {sum(z < 0 for z in by.values())} of {len(by)}\n    by class " + " ".join(f"{k} {x:+.4f}" for k, x in by.items()))
    for p in POS: m = pos == p; a, b = F.boot(d[m], yr[m], A); say(f"    {p} ({m.sum()}): {base[m].mean():.4f} -> {(base + d)[m].mean():.4f}, {d[m].mean():+.4f} [95% {a:+.4f}, {b:+.4f}], lower in {sum(d[m & (yr == c)].mean() < 0 for c in by)} of {len(by)}")
    S = {"ours": ours, "price": -lr, "half": place(ours) + place(-lr), "with price": six(new), "draft": -T.pick.values.astype(float)}; Q = {k: order(s) for k, s in S.items()}; f = lambda r: f"{100 * (r['now'] - r['was']):+.2f} [95% {100 * r['lo']:+.2f}, {100 * r['hi']:+.2f}], better in {r['better']} of {r['classes']}"
    say("  pairs right:"); [say(f"    {p}: " + ", ".join(f"{k} {against([Q[k][i]], [Q[k][i]])['now']:.1%}" for k in S) + f"; price on ours {f(against([Q['price'][i]], [Q['ours'][i]], .025))}; half on ours {f(against([Q['half'][i]], [Q['ours'][i]], .025))}") for i, p in enumerate(POS)]
    R = {k: against(Q["half"], Q[k], .025) for k in ("ours", "price")}; say("    all four: " + ", ".join(f"{k} {against(Q[k], Q[k])['now']:.1%}" for k in S)); [say(f"      {t}: {f(r)}") for t, r in (("half on ours", R["ours"]), ("half on price", R["price"]), ("price on ours", against(Q["price"], Q["ours"], .025)), ("with price's own order on ours", against(Q["with price"], Q["ours"], .025)))]
    if not rule: return
    r = np.random.default_rng(7); deals = []
    for _ in range(DEALS): z = lr.copy(); [z.__setitem__(np.where(cell == c)[0], r.permutation(lr[cell == c])) for c in np.unique(cell)]; deals.append((e(fit(z)) - base).mean())
    luck = float((np.array(deals) <= d.mean()).mean()); w = sum(z < 0 for z in by.values()); ok = {"1 error lower, its range wholly below 0": hi < 0, f"2 lower in {w} of {len(by)} classes ({NEED} asked)": w >= NEED, "3 half beats ours and the price alone": R["ours"]["now"] > R["ours"]["was"] and R["price"]["now"] > R["price"]["was"], f"4 dealt-out prices do as well {luck:.1%} of the time": luck < .05}
    say("  THE RULE"); [say(f"    {k}: {'holds' if z else 'FAILS'}") for k, z in ok.items()]; say(f"    {name}: {'PASSES' if all(ok.values()) else 'does not pass'}")


def rookies():
    o, P, v = [], [], []
    for p, S in F.SPEC.items(): g = lambda f: (lambda d: d[d.yr.between(FIRST, LAST)])(pd.read_csv(os.path.join(R2, f))); C = g(f"mean_run/{p.lower()}_ahead.csv"); w = future(p, C.merge(g(f"{p.lower()}_rookies.csv")[["yr", "pick", "y2", "y3"]], on=["yr", "pick"], how="left", validate="1:1"))[0]; o.append(C[["name", "yr", "pick"]].assign(pos=p)); P.append(C[[f"e_{r}" for r in S["rungs"]]].values / 100); v.append(w)
    return pd.concat(o, ignore_index=True), np.vstack(P), np.concatenate(v)


T, P, v = rookies(); assert T.yr.max() == LAST and T.yr.min() == FIRST and T.yr.nunique() == 12; OURS.update({IDOF[(a, b)]: p for a, b, p in zip(T.yr.astype(float), T.pick.astype(float), T.pos) if (a, b) in IDOF}); lr, seen, used = listed(T)
if CHECK:      # the join, the cleaning and the machinery; no real outcome beside a price
    del v; print(used); print(pd.crosstab(T.pos, T.yr, values=seen, aggfunc="mean").round(2)); ids = np.array([IDOF.get((float(a), float(b))) for a, b in zip(T.yr, T.pick)], object); print("no id:", T[[i is None for i in ids]][["name", "yr", "pick"]].values.tolist()); q = [(a, WHO.name.get(i)) for a, i in zip(T.name, ids) if i is not None and a.split()[-1].lower().strip(".") not in str(WHO.name.get(i)).lower()]; print("names that differ:", q); q = [(a, b, WHO.position.get(i)) for a, b, i in zip(T.name, T.pos, ids) if i is not None and b != WHO.position.get(i)]; print("positions that differ:", q); print("not listed, picked in the first 64:", T[~seen & (T.pick <= 64)][["name", "yr", "pick"]].values.tolist())
    for c in (2012, 2016, 2022): i = (T.yr == c).values; print(c, [(a, round(float(np.exp(b)))) for a, b in sorted(zip(T.name[i], lr[i]), key=lambda z: z[1])[:12]])
    n, d = clean((10, pd.DataFrame({"averagePick": [10., 50.], "draftsSelectedIn": [10., 5.]}, index=[12171, 10948])), (5, pd.DataFrame({"averagePick": [18., 50.], "draftsSelectedIn": [5., 5.]}, index=[12171, 10948])), 2017); assert n == 5 and list(d.index) == [12171] and d.avg.iloc[0] == 2, d      # late drafts come out, and a man only late drafts took leaves the list
    try: read(2012, "N", "NONE"); raise SystemExit("a missing file went through")
    except FileNotFoundError: pass
    six = np.array([(P[i] * np.diff([0.] + MARKS[p])).sum() for i, p in enumerate(T.pos)]); T["ours"] = pd.Series(-six).groupby([T.yr, T.pos]).rank().values; print("not on the list, in our first 5 of his class and position (hurt, or a hole in the file):", T[~seen & (T.ours <= 5) & (six > 5)][["name", "yr", "pos", "pick"]].values.tolist())
    def deal(r, bend=1.0): u = r.uniform(size=len(T)); Q = F.sig(bend * F.lgt(P)); return np.array([np.interp(u[i], np.r_[0, Q[i, ::-1]], np.r_[MARKS[p][-1] + 4, MARKS[p][::-1]]) if u[i] < Q[i, 0] else 0. for i, p in enumerate(T.pos)])      # outcomes that are true to our odds and to nothing else
    r = np.random.default_rng(1); v = deal(r); print("dealt outcomes reach the marks as often as our odds say:", [(round(float((v[(T.pos == p).values] >= MARKS[p][2]).mean()), 3), round(float(P[(T.pos == p).values, 2].mean()), 3)) for p in POS])
    for bend in (1.0, 1.4):
        z = [look("", T, P, deal(r, bend), lr, seen, used, "quick") for _ in range(20)]; print(f"20 deals of outcomes that depend on our odds alone (bend {bend}), real prices: error {np.mean([a for a, *_ in z]):+.5f} on average; its range wholly below 0 in {sum(h < 0 for _, h, _ in z)}, and {NEED}+ classes too in {sum(h < 0 and w >= NEED for _, h, w in z)}")
    truth = deal(r); look("made-up outcomes, a price that knows something", T, P, truth, truth * -.5 - six + r.normal(0, 8, len(T)), seen, used, True); sys.exit()
say("PLAN.md. Target: best two of Years 2-4 averaged (QB the best one). Error: log loss over the six marks. Order: pairs of one class and position in the right order, counted by the points between them. Drafted QB, RB, WR, TE, classes 2011-2022")
look("THE LOOK: redraft price just before Year 2 kicks off", T, P, v, lr, seen, used, True)
look("keeper price, same day (no rule)", T, P, v, *listed(T, "K"), False)
m = T.yr.between(2017, 2021).values; T2 = T[m].reset_index(drop=True); look("redraft price from drafts begun before Aug 15 (no rule; seasons 2018-2022: earlier ones and 2023 have no such cut, or one whose counts don't add up)", T2, P[m], v[m], *listed(T2, late="AUG15"), False); look("the look's price on those same classes (no rule)", T2, P[m], v[m], lr[m], seen[m], {k: x for k, x in used.items() if 2017 <= k <= 2021}, False)
open(os.path.join(HERE, "run.txt"), "w").write("\n".join(L) + "\n")
