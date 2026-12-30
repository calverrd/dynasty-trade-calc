"""python3 lab.py [check]  ->  run.txt. PLAN.md, filed with this file. Needs fpecr.parquet and db_playerids.csv (DynastyProcess, public) in RAW"""
import os, sys; CHECK = "check" in sys.argv; sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.expanduser("~/dec22_raw"); R2, P3 = (os.path.join(HERE, "..", x) for x in ("rookies_v2", "prospects_v3")); sys.path[:0] = [R2, P3]
import numpy as np, pandas as pd
import forms as F
from nextup import against, future, pairs
from live_on_b2s import SPEC as PS
from sklearn.linear_model import LogisticRegression
L = []; POS = list(F.SPEC); LAST, DEALS, A = 2023, 200, .0125      # NUMBERS.md N257: 200 deals; 97.5% ranges, two looks
def say(s=""): print(s, flush=True); L.append(s)
E = pd.read_parquet(os.path.join(RAW, "fpecr.parquet"), columns=["id", "pos", "ecr", "scrape_date"], filters=[("ecr_type", "==", "dp")]); E = E[E.pos.isin(POS)]; E["day"] = pd.to_datetime(E.scrape_date); E = E[E.day < "2024-02-01"].sort_values("ecr").drop_duplicates(["day", "id"]); E["place"] = E.groupby(["day", "pos"]).ecr.rank(method="first")
I = pd.read_csv(os.path.join(RAW, "db_playerids.csv"), low_memory=False); I = I[I.draft_year.le(LAST) & I.fantasypros_id.notna() & I.draft_ovr.notna()]; I["id"] = I.fantasypros_id.astype(float).astype(int).astype(str); I = I.drop_duplicates(["draft_year", "draft_ovr"]).set_index(["draft_year", "draft_ovr"]).id.to_dict(); E["id"] = E.id.astype(str).str.replace(r"\.0$", "", regex=True)


def listed(T, day, since=None):
    """each man's log rank at his position on the last list to `day` of his class's year (first list since, when given); T has pos, yr, pick"""
    o, seen, used = np.zeros(len(T)), np.zeros(len(T), bool), {}
    for y in sorted(T.yr.unique()):
        d = pd.Timestamp(day(y)); g = E[(E.day <= d) & (E.day > d - pd.Timedelta(days=45))] if since is None else E[(E.day >= pd.Timestamp(since(y))) & (E.day <= d)]; assert len(g), (y, d); w = g.day.max() if since is None else g.day.min(); used[int(y)] = str(w.date()); g = g[g.day == w]
        for p in POS: P = g[g.pos == p]; k = P.set_index("id").place.to_dict(); i = np.where((T.yr == y) & (T.pos == p))[0]; r = [k.get(I.get((float(y), float(T.pick.values[j])))) for j in i]; o[i] = [np.log(x if x else len(P) + 1) for x in r]; seen[i] = [x is not None for x in r]
    return o, seen, used


def look(name, T, P, v, marks, lr, seen, used, rule):
    """T: pos, yr, pick; P: our odds at the six marks; v: what he did; marks: {pos: six marks}"""
    n = len(T); yr, pos = T.yr.values, T.pos.values; cell = np.array([f"{a}{b}" for a, b in zip(yr, pos)]); M = np.array([marks[p] for p in pos], float); Y = (v[:, None] >= M - 1e-9) * 1; step = np.column_stack([M[:, 0], np.diff(M, axis=1)]); ours = (P * step).sum(1); every = np.ones(n, bool); lg = F.lgt(P); mine = np.log(pd.Series(-ours).groupby(cell).rank(method="first").values)      # his place by us, in the experts' own shape: so what their rank adds isn't only a bend in our odds
    def fit(x):
        out = np.zeros_like(P)
        for c in np.unique(yr):
            a, q = yr != c, yr == c; Z = []
            for u in [mine] + ([x] if x is not None else []):
                z = np.zeros(n); Z.append(z)
                for p in POS: z[pos == p] = u[pos == p] - u[a & (pos == p)].mean()
            X = lambda m: np.column_stack([lg[m].ravel()] + [np.repeat(z[m], 6) for z in Z]); out[q] = np.minimum.accumulate(LogisticRegression(C=1e6, max_iter=2000).fit(X(a), Y[a].ravel()).predict_proba(X(q))[:, 1].reshape(-1, 6), 1)
        return out
    def place(s): return pd.Series(s).groupby(cell).rank(pct=True).values
    def order(s): return [pairs(s[pos == p], v[pos == p], yr[pos == p], every[pos == p]) for p in POS]
    e = lambda p: F.ll(Y, p).mean(1); base = e(fit(None)); d = e(fit(lr)) - base; lo, hi = F.boot(d, cell, A); by = {int(c): d[yr == c].mean() for c in np.unique(yr)}; half = place(ours) + place(-lr)
    say(f"\n######## {name}: {n} drafted, {seen.mean():.0%} on the list; lists of {', '.join(used.values())}"); say(f"  error: ours as it stands {e(P).mean():.4f}, ours again {base.mean():.4f}, with experts {(base + d).mean():.4f}: {d.mean():+.4f} [97.5% {lo:+.4f}, {hi:+.4f}]; by class " + " ".join(f"{k} {x:+.4f}" for k, x in by.items()) + "; by position " + " ".join(f"{p} {d[pos == p].mean():+.4f}" for p in POS))
    S = {"ours": ours, "experts": -lr, "half": half, "draft": -T.pick.values.astype(float)}; Q = {k: order(s) for k, s in S.items()}; say("  pairs right: " + "; ".join(f"{p} " + " ".join(f"{k} {against([Q[k][i]], [Q[k][i]])['now']:.1%}" for k in S) for i, p in enumerate(POS)))
    R = {k: against(Q["half"], Q[k], .025) for k in ("ours", "experts", "draft")}; x = against(Q["experts"], Q["ours"], .025); f = lambda r: f"{100 * (r['now'] - r['was']):+.2f} [{100 * r['lo']:+.2f}, {100 * r['hi']:+.2f}], better in {r['better']} of {r['classes']}"; say(f"  all four: ours {R['ours']['was']:.1%}, experts {R['experts']['was']:.1%}, half {R['ours']['now']:.1%}, draft {R['draft']['was']:.1%}; half on ours {f(R['ours'])}; half on experts {f(R['experts'])}; experts on ours {f(x)}")
    if not rule: return
    r = np.random.default_rng(7); deals = []
    for _ in range(DEALS): z = lr.copy(); [z.__setitem__(np.where(cell == c)[0], r.permutation(lr[cell == c])) for c in np.unique(cell)]; deals.append((e(fit(z)) - base).mean())
    luck = float((np.array(deals) <= d.mean()).mean()); need = len(by) - 1; ok = {f"1 error lower, its range wholly below 0": hi < 0, f"2 lower in {sum(z < 0 for z in by.values())} of {len(by)} classes ({need} asked)": sum(z < 0 for z in by.values()) >= need, "3 half beats ours and the experts alone": R["ours"]["now"] > R["ours"]["was"] and R["experts"]["now"] > R["experts"]["was"], f"4 dealt-out ranks do as well {luck:.1%} of the time": luck < .05}
    say("  THE RULE"); [say(f"    {k}: {'holds' if z else 'FAILS'}") for k, z in ok.items()]; say(f"    {name}: {'PASSES' if all(ok.values()) else 'does not pass'}")


def rookies(k, first):
    o, P, v = [], [], []
    for p, S in F.SPEC.items(): C = pd.read_csv(os.path.join(R2, "mean_run", f"{p.lower()}_ahead.csv")); C = C[C.yr <= LAST]; w = future(p, C.merge(pd.read_csv(os.path.join(R2, f"{p.lower()}_rookies.csv"))[["yr", "pick", "y2", "y3"]], on=["yr", "pick"], how="left", validate="1:1"))[0]; m = (C.yr >= first).values; o.append(C[m][["name", "yr", "pick"]].assign(pos=p)); P.append(C[m][[f"{k}_{r}" for r in S["rungs"]]].values / 100); v.append(w[m])
    return pd.concat(o, ignore_index=True), np.vstack(P), np.concatenate(v)


def prospects():
    """live_on_b2s keeps three of the six marks on file, so the six are built again by its own functions, each class held out"""
    import live_on_b2s as B; o, P, v = [], [], []
    for p in POS: D, _ = B.frame(p); D = D[D.yr.between(2011, LAST)].reset_index(drop=True); q = np.zeros((len(D), 6)); [q.__setitem__((D.yr == c).values, B.odds(p, D[D.yr != c], D[D.yr == c], "two", B.SIX[p])) for c in range(2020, LAST + 1)]; m = (D.yr >= 2020).values; o.append(D[m][["yr", "pick"]].assign(pos=p)); P.append(q[m]); v.append(D.best_two.values[m].astype(float))
    return pd.concat(o, ignore_index=True), np.vstack(P), np.concatenate(v), {p: B.SIX[p] for p in POS}


MARKS = {p: S["rungs"] for p, S in F.SPEC.items()}
if CHECK:      # the join and the machinery; no real outcome beside a rank
    T, P, v = rookies("e", 2019); lr, seen, used = listed(T, lambda y: f"{y + 1}-01-31"); print(used); print(pd.crosstab([T.pos], T.yr, values=seen, aggfunc="mean").round(2)); print("not listed, picked in the first 100:", T[~seen & (T.pick <= 100)][["name", "yr", "pick"]].values.tolist()); print("rank tie with the draft, by class and position:", round(float(np.mean([np.corrcoef(pd.Series(lr[(T.yr == a) & (T.pos == b)]).rank(), T.pick[(T.yr == a) & (T.pos == b)])[0, 1] for a in T.yr.unique() for b in POS])), 2))
    r = np.random.default_rng(1); fake = np.maximum(6 + 40 * P[:, 2] + r.normal(0, 4, len(T)), 0); good = -fake + r.normal(0, 3, len(T)); look("made-up outcomes, real ranks", T, P, fake, MARKS, lr, seen, used, True); look("made-up outcomes, a rank that knows them", T, P, fake, MARKS, good, seen, used, True); sys.exit()
say("PLAN.md. Error: log loss over the six marks. Order: pairs of one class and position in the right order, counted by the points between them. Classes to 2023 only")
T, P, v = rookies("e", 2019); look("Rookies 2.0, end of the rookie year", T, P, v, MARKS, *listed(T, lambda y: f"{y + 1}-01-31"), True)
for k, d in ((4, "10-09"), (8, "11-06"), (12, "12-04")): T, P, v = rookies(k, 2020); look(f"Rookies 2.0 after game {k} (no rule)", T, P, v, MARKS, *listed(T, lambda y: f"{y}-{d}"), False)
T, P, v, m = prospects(); ENDS = {2020: "04-25", 2021: "05-01", 2022: "04-30", 2023: "04-29"}; look("Prospects 2.0, a month after the draft", T, P, v, m, *listed(T, lambda y: f"{y}-05-31"), True)
look("Prospects 2.0, first list of draft week's end (no rule)", T, P, v, m, *listed(T, lambda y: pd.Timestamp(f"{y}-{ENDS[y]}") + pd.Timedelta(days=6), lambda y: f"{y}-{ENDS[y]}"), False); look("Prospects 2.0, the last list before draft day (no rule)", T, P, v, m, *listed(T, lambda y: pd.Timestamp(f"{y}-{ENDS[y]}") - pd.Timedelta(days=3)), False)
open(os.path.join(HERE, "run.txt"), "w").write("\n".join(L) + "\n")
