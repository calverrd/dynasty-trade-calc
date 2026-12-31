"""Prospects 2.0 at WR and RB: the page's odds averaged with prospects_v3's (`half_v3`), against the page as it is, on error AND on order. PLAN.md, filed with this file before its run.

    python3 lab.py trial      # results shuffled inside each class (nothing real is scored), and how often odds that are exactly right would fail rule (c)
    python3 lab.py            # the one scored run: lab.txt, lab.json, and for a position that passes odds_<POS>.csv for the page builder

The page's odds are live_on_b2s.odds, v3's are wr_model_v3.v3 / pos_model.new, the average is p2_refine's `half_v3` (its lo, loss and boot), pairs and ranges are nextup.pairs / against, as in order.py.
"""
import json, os, subprocess, sys, tempfile
TRIAL = "trial" in sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]; B = os.path.join(HERE, ".."); V3 = os.path.join(B, "prospects_v3"); sys.path[:0] = [os.path.join(B, "rookies_v2"), V3]
import importlib.util
import numpy as np, pandas as pd
import live_on_b2s as L
from nextup import against, pairs
_s = importlib.util.spec_from_file_location("p2_refine_lab", os.path.join(B, "p2_refine", "lab.py")); P2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P2)      # by path: this file is called lab.py too
FIRST, LAST = L.FIRST, L.LAST      # 2011-2023: every class the page trains on, 2011 the owner's floor
FORWARD = P2.FORWARD               # 2016: p2_refine's forward-in-time start (five earlier classes to learn from)
A95 = .05                          # 95% ranges, as order.md
WORSE = -.005                      # rule (b): the low end of the order's range may be at most half a pair in 100 below the page's order (the brief, Dec 29; a judgment, no test behind it)
OFF, SMALL = .08, 20               # rule (c): 8 points, bands of 20+ players: rookies_v2/PLAN.md rule 1
BANDS = [0, .1, .3, .5, .7, .9, 1.01]      # rule (c): the bands of the same rule
NEED = P2.NEED                     # rule (d): 8 of 13 classes, p2_refine's
SIMS = 2000                        # made-up classes drawn from the odds themselves: rule (c)'s own miss rate, and the luck reading beside it (the worst band against the worst band of odds that are exactly right, 95%)
SHUF = 100                         # trial only: shuffles, both models refit on each, for how often luck passes rules (a) and (b)
out = []
def say(s=""): print(s, flush=True); out.append(s)
half = lambda a, b: 1 / (1 + np.exp(-(P2.lo(a) + P2.lo(b)) / 2))


def rows(pos):
    """the page's rows (live_on_b2s.frame) and v3's columns for the same players in the same order. A 2027 prospect: his pick and rank as the page has them now, his college numbers from the inputs file by name"""
    D, _ = L.frame(pos); D = D[D.yr >= FIRST].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); assert D.loc[D.yr > LAST, ["best_two", "best_any"]].isna().all().all(), "a 2024-2026 result is in the files: stop"
    f = os.path.join(V3, f"{pos.lower()}_inputs.csv"); I = pd.read_csv(f); done, new = I[I.status != "projected"], I[I.status == "projected"]; b = D[D.st == "proj"]; r = b.rk if pos == "WR" else b.pick.rank(method="first")
    k = pd.DataFrame(dict(yr=b.yr, name=b.n, pick=b.pick.astype(float), rank=r.astype(int))).merge(new.drop(columns=["pick", "rank"]).drop_duplicates(["yr", "name"]), on=["yr", "name"], how="left")
    lost = k.name[k.seasons.isna()].tolist()
    with tempfile.TemporaryDirectory() as t: g = os.path.join(t, "i.csv"); pd.concat([done, k], ignore_index=True).to_csv(g, index=False); V = L.W.on(L.W.load(g), "two") if pos == "WR" else L.PM.on(L.PM.load(pos, g), "two")
    V = D[["yr", "pick"]].merge(V, on=["yr", "pick"], how="left", validate="1:1"); t = (D.yr <= LAST).values; assert len(V) == len(D) and np.allclose(V.best[t], D.best_two[t]) and V["rank"].notna().all()
    return D, V, lost


def two(pos, D, V, tr, te):
    """odds for the rows `te` at the six marks from fits on the rows `tr`: the page's, and v3's"""
    S = L.SIX[pos]; all_ = L.W.MARKS if pos == "WR" else L.PM.SPEC[pos]["marks"]; f = L.W.v3 if pos == "WR" else L.PM.new(L.PM.SPEC[pos])
    return L.odds(pos, D[tr], D[te], "two", S), f(V[tr], V[te])[:, [all_.index(k) for k in S]]


def folds(pos, D, V, start=FIRST, forward=False):
    a, b = np.full((len(D), 6), np.nan), np.full((len(D), 6), np.nan); yr = D.yr.values
    for c in range(start, LAST + 1): te = yr == c; tr = (yr < c) if forward else (yr != c) & (yr <= LAST); a[te], b[te] = two(pos, D, V, tr, te)
    return a, b


def bands(P, Y):
    """what it said and what happened, each mark, each band: [(mark's place, lo, hi, players, said, did)]"""
    o = []
    for j in range(P.shape[1]):
        for u, v in zip(BANDS, BANDS[1:]):
            m = (P[:, j] >= u) & (P[:, j] < v)
            if m.sum() >= SMALL: o.append((j, u, v, int(m.sum()), float(P[m, j].mean()), float(Y[m, j].mean())))
    return o


def worst(b): return max(abs(x[4] - x[5]) / np.sqrt(x[4] * (1 - x[4]) / x[3]) for x in b)      # the band furthest off, in its own standard errors


def luck(P, seed=5):
    """odds P taken as exactly right, results drawn from them (one draw a player, so his marks agree): how often rule (c) fails, and the 95% mark of the worst band"""
    r = np.random.default_rng(seed); q = [bands(P, r.random((len(P), 1)) < P) for _ in range(SIMS)]; return float(np.mean([any(abs(x[4] - x[5]) > OFF for x in b) for b in q])), float(np.quantile([worst(b) for b in q], 1 - A95))


def position(pos):
    S, h = np.array(L.SIX[pos]), L.SPEC[pos]["head"]; H = list(S).index(h); step = np.r_[S[0], np.diff(S)]; D, V, lost = rows(pos); t = (D.yr <= LAST).values; A, VA = D[t].reset_index(drop=True), V[t].reset_index(drop=True); N, VN = D[~t].reset_index(drop=True), V[~t].reset_index(drop=True); yr, n = A.yr.values, len(A)
    page = pd.read_csv(os.path.join(V3, "live_on_b2s.csv")); page = page[(page.pos == pos)].reset_index(drop=True); pa = A[["yr", "pick"]].merge(page, on=["yr", "pick"], how="left")
    if TRIAL:
        o, v = folds(pos, A, VA); say(f"\n{pos}: if the odds were exactly right, rule (c) as written would still fail {luck(half(o, v))[0]:.0%} of the time for the average, {luck(o)[0]:.0%} for the page's"); r = np.random.default_rng(5); real, got = A.best_two.values.copy(), []
        for _ in range(SHUF):
            for c in np.unique(yr): i = np.where(yr == c)[0]; A.loc[i, "best_two"] = real[r.permutation(i)]
            VA["best"] = VA["best_two"] = A.best_two.values; b = A.best_two.values; o, v = folds(pos, A, VA); q = half(o, v); y = b[:, None] >= S - 1e-9; e = P2.boot((P2.loss(y, q) - P2.loss(y, o)).mean(1), yr, A95); w = against([pairs(q @ step, b, yr, np.ones(n, bool))], [pairs(o @ step, b, yr, np.ones(n, bool))], A95 / 2); got.append((e[1] < 0, w["now"] > w["was"] and w["lo"] > WORSE))
        say(f"{pos}: {SHUF} shuffles, both models refit: luck passes (a) {np.mean([x[0] for x in got]):.0%}, (b) {np.mean([x[1] for x in got]):.0%}, both {np.mean([all(x) for x in got]):.0%}. The last shuffle in full:")
        VA["best"] = VA["best_two"] = A.best_two.values
    best = A.best_two.values.astype(float); Y = best[:, None] >= S - 1e-9; old, v3 = folds(pos, A, VA); new = half(old, v3); assert (np.diff(new, axis=1) <= 1e-9).all() and np.isfinite(new).all() and np.abs(new - old).max() > .01
    if not TRIAL:
        gap = np.abs(old @ step - pa.points).max(), np.abs(100 * old[:, H] - pa.p_head).max(); say(f"\n==== {pos}: {n} drafted, classes {FIRST}-{LAST}, {int(Y[:, H].sum())} at {h}+; hits at {'/'.join(map(str, S))}: {'/'.join(map(str, Y.sum(0)))} ====\nthe page's odds and points here against its own file: largest gap {gap[1]:.4f} points of odds, {gap[0]:.5f} of order points"); assert gap[0] < .001 and gap[1] < .01
        w = pd.read_csv(os.path.join(V3, f"{pos.lower()}_odds.csv")); w = A[["yr", "pick"]].merge(w, on=["yr", "pick"], how="left"); g3 = np.abs(100 * v3 - w[[f"two_p{k}" for k in S]].values).max(); say(f"v3's odds against its own file: largest gap {g3:.3f} points of odds"); assert g3 < .01
    lo_, ln = P2.loss(Y, old), P2.loss(Y, new); d = (ln - lo_).mean(1); a, b, won = P2.boot(d, yr, A95); every = np.ones(n, bool)
    say(f"error, six marks: page {lo_.mean():.4f}, average {ln.mean():.4f}, change {d.mean():+.4f} [95% {a:+.4f}, {b:+.4f}], lower in {won} of {len(np.unique(yr))} classes")
    say("  at each mark: " + "  ".join(f"{k}+ {x:+.4f}" for k, x in zip(S, (ln - lo_).mean(0)))); say(f"  AUC at {h}+: {P2.roc_auc_score(Y[:, H], old[:, H]):.3f} to {P2.roc_auc_score(Y[:, H], new[:, H]):.3f}")
    pt = {"page": old @ step, "average": new @ step, "draft": -A.pick.values.astype(float), "v3": v3 @ step}; pr = {k: pairs(x, best, yr, every) for k, x in pt.items()}; vs = lambda x, y: against([pr[x]], [pr[y]], A95 / 2)
    line = lambda x: f"{x['now']:.2%} against {x['was']:.2%}: {100 * (x['now'] - x['was']):+.2f} [95% {100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}], better in {x['better']} of {x['classes']} classes"
    O = vs("average", "page"); say(f"order, pairs right in 100: average against the page's   {line(O)}\n  average against draft order  {line(vs('average', 'draft'))}\n  the page against draft order {line(vs('page', 'draft'))}\n  v3 alone against the page's  {line(vs('v3', 'page'))}")
    bn, bo = bands(new, Y), bands(old, Y); miss = [x for x in bn if abs(x[4] - x[5]) > OFF]; f = lambda x: f"{S[x[0]]}+ {100 * x[1]:.0f}-{100 * min(x[2], 1):.0f}%: said {100 * x[4]:.0f}, did {100 * x[5]:.0f} ({x[3]})"
    say(f"said and did, {len(bn)} bands of {SMALL}+: average, more than 8 points off: {'; '.join(map(f, miss)) or 'none'}\n  the page as it is ({len(bo)} bands): {'; '.join(f(x) for x in bo if abs(x[4] - x[5]) > OFF) or 'none'}\n  every band of the average: " + "; ".join(map(f, bn)))
    lk, l0 = luck(new), luck(old); fine = worst(bn) <= lk[1]; say(f"  beside the rule: the average's worst band is {worst(bn):.2f} standard errors off; odds exactly right stay under {lk[1]:.2f} 95% of the time and fail (c) as written {lk[0]:.0%} of the time -> {'inside' if fine else 'OUTSIDE'} luck. The page's worst {worst(bo):.2f} against {l0[1]:.2f}. Players-weighted miss over all bands: average {100 * np.average([abs(x[4] - x[5]) for x in bn], weights=[x[3] for x in bn]):.2f} points, page {100 * np.average([abs(x[4] - x[5]) for x in bo], weights=[x[3] for x in bo]):.2f}")
    K = int(Y[:, H].sum()); top = {k: int(Y[np.argsort(-x, kind='stable')[:K], H].sum()) for k, x in pt.items()}; say(f"hits in the first {K} names by points, all classes in one list: page {top['page']}, average {top['average']}, v3 {top['v3']}, first {K} drafted {top['draft']}")
    fo, fv = folds(pos, A, VA, FORWARD, True); m = yr >= FORWARD; fn = half(fo, fv); fd = (P2.loss(Y[m], fn[m]) - P2.loss(Y[m], fo[m])).mean(1); x, z, w_ = P2.boot(fd, yr[m], A95); F = against([pairs(fn @ step, best, yr, m)], [pairs(fo @ step, best, yr, m)], A95 / 2)
    say(f"forward in time, {FORWARD}-{LAST} ({int(m.sum())} players): error {fd.mean():+.4f} [95% {x:+.4f}, {z:+.4f}], lower in {w_} of {LAST - FORWARD + 1}; order {line(F)}")
    R = {"a error": bool(b < 0), "b order": bool(O["now"] > O["was"] and O["lo"] > WORSE), "c said and did": not miss, "d classes": bool(won >= NEED), "e head mark": bool((ln - lo_)[:, H].mean() <= 0)}; ok = all(R.values()); only_c = fine and [k for k, x in R.items() if not x] == ["c said and did"]; say(f"THE RULE, {pos}: " + ", ".join(f"({k}) {'yes' if x else 'NO'}" for k, x in R.items()) + f"   -> {'PASS' if ok else 'FAILS ON (c) ALONE, inside luck: not a pass, back to the owner' if only_c else 'FAIL'}")
    res = dict(n=n, error=float(d.mean()), lo=a, hi=b, won=won, order=O, draft=vs("average", "draft"), rules=R, passed=ok, c_alone=only_c, luck=dict(fails=lk[0], limit=lk[1], worst=worst(bn), page_worst=worst(bo)), top=top, forward=dict(error=float(fd.mean()), order=F), bands=[dict(mark=int(S[x[0]]), lo=x[1], hi=x[2], n=x[3], said=x[4], did=x[5]) for x in bn])
    if TRIAL: return res
    M = A.assign(o=100 * old[:, H], q=100 * new[:, H], po=pt["page"], pn=pt["average"]); M["dp"] = M.pn - M.po; say(f"past players, moved most in order points ({h}+ odds, points, what he did):"); [say(f"  {r.yr} {r.n} (pick {r.pick:.0f}): {r.o:.0f}% to {r.q:.0f}%, {r.po:.1f} to {r.pn:.1f}, did {r.best_two:.1f}") for r in pd.concat([M.nlargest(6, "dp"), M.nsmallest(6, "dp")]).itertuples()]
    co, cv = two(pos, pd.concat([A, N], ignore_index=True), pd.concat([VA, VN], ignore_index=True), np.arange(len(D)) < n, np.arange(len(D)) >= n); cn = half(co, cv); C = N.assign(o=100 * co[:, H], q=100 * cn[:, H], po=co @ step, pn=cn @ step); C["dq"] = C.q - C.o
    pc = N[["yr", "pick"]].assign(name=N.n).merge(page, on=["yr", "name"], how="left"); assert np.abs(C.po - pc.points).max() < .001; say(f"2027 prospects with no college numbers on file (they get the average for their slot): {', '.join(lost) or 'none'}")
    for y in (2025, 2026, 2027):
        c = C[C.yr == y]; ro, rn = c.po.rank(ascending=False, method="first"), c.pn.rank(ascending=False, method="first"); g = c.assign(ro=ro, rn=rn).loc[c.dq.abs().sort_values(ascending=False).index[:6]]; say(f"  {y} ({len(c)}): " + "; ".join(f"{r.n} {r.o:.0f}% to {r.q:.0f}% (order {r.ro:.0f} to {r.rn:.0f})" for r in g.itertuples()))
    if ok or only_c:
        P = np.vstack([new, cn]); T = pd.DataFrame(dict(pos=pos, yr=D.yr, name=D.n, pick=D.pick, status=D.status, odds_from=np.where(t, "fits without his class", f"fits on {FIRST}-{LAST}"))); T = T.assign(**{f"p{k}": (100 * P[:, j]).round(3) for j, k in enumerate(S)}); T["tier"] = [next(q for q, c in L.SPEC[pos]["tiers"].items() if x >= c) for x in 100 * P[:, H]]; T["points"] = (P @ step).round(4); T.to_csv(os.path.join(HERE, f"odds_{pos}.csv"), index=False); say(f"wrote odds_{pos}.csv: {len(T)} rows")
    return res


if __name__ == "__main__":
    if not TRIAL: assert not subprocess.check_output(["git", "-C", HERE, "status", "--porcelain", "--", "PLAN.md", "lab.py"], text=True).strip(), "commit PLAN.md and lab.py as they are first"
    say("p2_average/lab.py" + (", trial: results shuffled inside each class, both models refit on them" if TRIAL else f": the page's odds averaged with v3's, against the page. Target B2S (best two of Years 1-3 averaged). Classes {FIRST}-{LAST}, {LAST - FIRST + 1} classes, each held out. Differences are full-sample points; brackets are 95% ranges from redrawing classes")); r = {p: position(p) for p in ("WR", "RB")}
    if not TRIAL: json.dump(r, open(os.path.join(HERE, "lab.json"), "w"), indent=1)
    open(os.path.join(HERE, "trial.txt" if TRIAL else "lab.txt"), "w").write("\n".join(out) + "\n")
