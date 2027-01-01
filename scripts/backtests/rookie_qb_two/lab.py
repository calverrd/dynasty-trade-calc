"""J132: a rookie quarterback's projected points on Rookies 2.0 as two numbers (the chance he has a season that counts in Years 2-4, and his points if he does) in place of one. PLAN.md has the plan and the pass rule.

    python3 lab.py --selftest          # made-up results only
    python3 lab.py > out/run.txt       # once
    python3 lab.py --own > out/own.txt # once: Amendment 1, the chance to play with a correction of its own
"""
import os, sys, warnings
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); sys.path[:0] = [BT, os.path.join(BT, "rookies_v2")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import ahead as A, forms as F, grade as G; sys.argv = ARGS
from stamp import stamp
MARKS = [.01, *[float(x) for x in range(2, 31, 2)]]      # .01 = a season that counts at all in Years 2-4 (the marks the page's own projection is read off, N249, and this one)
A.GRID = MARKS; S = F.SPEC["QB"]; STAGES = {"draft day": 0, "after Game 12": 12, "the season's end": F.FINAL}      # what the page shows a quarterback: his draft-day odds until his team's 12th game (N256), then the model
DRAWS, CLASSES = 20000, 8


def data(v=None):
    R, W = G.load("QB"); R = R[R.yr <= G.LAST].reset_index(drop=True); W = W[W.yr <= G.LAST]; real, know = A.future("QB", R); know = know if v is None else np.where(np.isnan(know), np.nan, v); return dict(R=R, yr=R.yr.values, v=know, prior=A.draft_day("QB", R), D=A.season(R, W, S, A.KS + [16]), var=A.spread(W, R, S))


Z = {}
def take(z): Z.update(z)
def curves(c):
    """class c's chances at every mark, at each stage, from fits without it. Draft day: the plain refit of his draft-day odds, as the page shows"""
    D, pr, yr, v = Z["D"], Z["prior"][c], Z["yr"], Z["v"]; f, *_ = A.blend(D, pr, Z["var"], v, yr, S, (c,), "QB"); q = yr == c; out = {}
    keep = A.middle; A.middle = lambda P, g: P.copy()      # blend's `odds(fine=True)` ends in middle(curve): hand back the curve itself
    try:
        for n, k in STAGES.items():
            if k == 0: P = A.plain(pr, v, (yr != c) & ~np.isnan(v), MARKS)(pr[q])
            else: P = f(D[(D.k.values == k) & q[D.i.values]], pr, True)[1]
            out[n] = np.minimum.accumulate(P, 1)
    finally: A.middle = keep
    return c, out


def own(c):
    """Amendment 1: class c's chance of a season that counts, the four forms averaged, then a stretch learned on that chance alone (blend's own is learned on 16+ to 26+ points). Draft day stays as it is"""
    D, pr, yr, v, var = Z["D"], Z["prior"][c], Z["yr"], Z["v"], Z["var"]; E = D[D.k == F.FINAL]; yes = (yr != c) & ~np.isnan(v); i = D.i.values; w = 1 / np.bincount(i)[i]; M = [.01]; H = np.full((len(D), 1), np.nan); Y = (v[i][:, None] >= .01 - 1e-9) * 1
    for j in np.unique(yr[yes]): a = yes & (yr != j); X = A.inputs(D, pr, A.pull(E, var, pr, a)); r, q = a[i], yr[i] == j; H[q] = np.mean([A.fit(f, X[r], v[i][r], w[r], M)(X[q]) for f in A.FORMS], 0)
    r = yes[i]; st = A.stretch(H[r], Y[r], w[r]); X = A.inputs(D, pr, A.pull(E, var, pr, yes)); q = yr == c; go = [A.fit(f, X[r], v[i][r], w[r], M) for f in A.FORMS]
    return c, {n: st(np.mean([g(X[(D.k.values == k) & q[i]]) for g in go], 0))[:, 0] for n, k in STAGES.items() if k}


def at(P, q):
    """the points his chance falls through q at, straight lines between marks; 0 when he never gets there"""
    x = np.array([0., *MARKS[1:]]); out = np.zeros(len(P))
    for i, (p, t) in enumerate(zip(P, np.broadcast_to(q, len(P)))):
        if p[0] <= t: continue
        j = int(np.argmax(p <= t)) if (p <= t).any() else len(p) - 1; out[i] = x[j] if p[j] > t else x[j - 1] + (p[j - 1] - t) / max(p[j - 1] - p[j], 1e-12) * (x[j] - x[j - 1])
    return out


def crps(P, y): x = np.array([0., *MARKS[1:]]); e = (P - (y[:, None] >= np.array(MARKS)[None] - 1e-9)) ** 2; return ((e[:, :-1] + e[:, 1:]) / 2 * np.diff(x)).sum(1)


def rows(z, jobs=4, mend=False):
    """every quarterback at every stage: today's one number (the middle) with the misses of the other classes' men around it, and the two numbers' whole curve"""
    take(z); yr, v = z["yr"], z["v"]; know = ~np.isnan(v); cs = np.unique(yr[know])
    if jobs > 1:
        with ProcessPoolExecutor(jobs, initializer=take, initargs=(z,)) as ex: C = dict(ex.map(curves, cs))
    else: C = dict(curves(c) for c in cs)
    o = []; C1 = {}
    if mend:
        with ProcessPoolExecutor(jobs, initializer=take, initargs=(z,)) as ex: C1 = dict(ex.map(own, cs))
    top = MARKS.index(16.0)
    for n in STAGES:
        P = np.full((len(yr), len(MARKS)), np.nan)
        for c in cs:
            P[yr == c] = C[c][n]
            if mend and n in C1[c]: b = P[yr == c]; b[:, 0] = np.maximum(C1[c][n], b[:, top]); b[:, 1:top] = np.minimum(b[:, 1:top], b[:, :1]); P[yr == c] = b      # the page's odds at 16+ and up stay as they are; the marks under 16 give way
        m, play, ifp = np.full(len(yr), np.nan), P[:, 0], np.full(len(yr), np.nan); m[know] = at(P[know], .5); ifp[know] = at(P[know], play[know] / 2); d = np.full_like(P, np.nan)
        for c in cs: q, t = (yr == c) & know, (yr != c) & know; left = v[t] - m[t]; d[q] = (np.clip(m[q][:, None] + left[None], 0, None)[:, :, None] >= np.array(MARKS)[None, None] - 1e-9).mean(1)
        o.append(pd.DataFrame(dict(stage=n, yr=yr, who=z["R"].name, pick=z["R"].pick, y=v, now=m, plays=play, if_plays=ifp, one=np.nan, two=np.nan))[know].assign(one=crps(d[know], v[know]), two=crps(P[know], v[know])))
    return pd.concat(o, ignore_index=True)


def verdict(R):
    g = R.groupby("yr")[["one", "two"]].sum().sort_index().values; f = lambda w: (w @ g[:, 1]) / (w @ g[:, 0]) - 1; n = len(g); W = np.random.default_rng(132).multinomial(n, np.full(n, 1 / n), DRAWS).astype(float); lo, hi = np.quantile(f(W), [.025, .975]); b = int((g[:, 1] < g[:, 0]).sum()); q = R[R.y > 0]; a, c = (q.y - q.now).abs().mean(), (q.y - q.if_plays).abs().mean()
    return dict(all=float(f(np.ones(n))), lo=lo, hi=hi, better=b, n=n, was=a, now=c, ok=bool(hi < 0 and b >= CLASSES and c < a))


def selftest(n=8):
    """'mix': each man's result drawn from our own curve (two kinds of men, as the plan believes: it has to pass). 'line': nearly everybody plays (8 in 100 don't, at random) and lands evenly around today's number (it mustn't)"""
    z = data(); know = ~np.isnan(z["v"]); take(z); rng = np.random.default_rng(9); full = {c: curves(c)[1]["the season's end"] for c in np.unique(z["yr"][know])}; P = np.vstack([full[c] for c in sorted(full)]); o = np.argsort(z["yr"][know], kind="stable"); base = np.full((len(know), len(MARKS)), np.nan); base[np.where(know)[0][o]] = P; x = np.array([0., *MARKS[1:]])
    def world(k):
        v = np.full(len(know), np.nan); u = rng.random(know.sum())
        if k == "mix": j = (base[know] > u[:, None]).sum(1); v[know] = np.where(j > 0, x[np.clip(j - 1, 0, len(x) - 1)] + 2 * rng.random(len(u)), 0)
        else: m = np.maximum(at(base[know], .5), 6); v[know] = np.where(rng.random(len(u)) < .08, 0, np.clip(m + 3 * rng.standard_normal(len(u)), 1, 30))
        return verdict(rows({**z, "v": v}))
    for k in ("mix", "line"): V = [world(k) for _ in range(n)]; print(f"world '{k}': passes {sum(v['ok'] for v in V)} of {n}; middle change {np.median([v['all'] for v in V]):+.3f}", flush=True)
    a = rows(z, 4); v = z["v"].copy(); v[z["yr"] == 2018] = 0; b = rows({**z, "v": v}, 4); s = (a.yr == 2018).values; assert np.allclose(a.plays[s], b.plays[s]) and np.allclose(a.now[s], b.now[s]) and not np.allclose(a.plays[~s], b.plays[~s]); print("a class's own results don't reach its numbers; other classes' do")
    t = np.array([[.4] * 6 + [0.] * 10, [.9] * 11 + [0.] * 5]); assert at(t, .5)[0] == 0 and 10 <= at(t, t[:, 0] / 2)[0] <= 12 and 20 <= at(t, .5)[1] <= 22; print("the readings are right on two curves drawn by hand")


def amend():
    """Amendment 1's one look: the chance to play, said and came, with its own correction against without"""
    z = data(); a, b = rows(z), rows(z, mend=True); k = a.stage != "draft day"; e = lambda R: F.ll((R.y.values > 0) * 1., R.plays.values); d = pd.DataFrame(dict(yr=a.yr[k], was=e(a[k]), now=e(b[k]))); lo, hi = F.boot((d.now - d.was).values, d.yr.values, .025); g = d.groupby("yr").sum(); V, W = verdict(a), verdict(b); ok = d.now.mean() < d.was.mean() and hi <= 0 and W["ok"] and W["all"] <= V["all"] + .01
    print(f"Error of the chance to play after Game 12 and at the season's end: {d.was.mean():.4f} to {d.now.mean():.4f}, {d.now.mean() - d.was.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}], better in {(g.now < g.was).sum()} of {len(g)} classes"); print(f"The two numbers against today's one: {V['all']:+.1%} before, {W['all']:+.1%} [{W['lo']:+.1%}, {W['hi']:+.1%}] with it, {W['better']} of {W['n']} classes; among those who played {V['now']:.2f} before, {W['now']:.2f} with it\n\nTHE RULE: {'PASS' if ok else 'no pass'}\n")
    for n, R in (("before", a), ("with it", b)):
        for s, g in R[k].groupby("stage", sort=False): c = pd.cut(g.plays, [0, .25, .5, .75, 1]); print(f"  {n}, {s}: said and came " + "; ".join(f"{100 * q.plays.mean():.0f}% / {100 * (q.y > 0).mean():.0f}% ({len(q)})" for _, q in g.groupby(c, observed=True)) + f"; all {100 * g.plays.mean():.0f}% / {100 * (g.y > 0).mean():.0f}%")
    b.round(4).to_csv(os.path.join(HERE, "out", "own.csv"), index=False)


if __name__ == "__main__":
    print(stamp(__file__))
    if "--own" in sys.argv: amend(); sys.exit()
    if "--selftest" in sys.argv: selftest(); sys.exit()
    R = rows(data()); R.round(4).to_csv(os.path.join(HERE, "out", "rows.csv"), index=False); V = verdict(R); n = R[R.stage == "draft day"]
    print(f"Rookies 2.0, quarterbacks: {len(n)} drafted in classes {n.yr.min()}-{n.yr.max()}, each scored by fits that never saw his class; result = his best season of Years 2-4 (8+ games; none = 0), {(n.y > 0).sum()} had one")
    print(f"\nThe two numbers against today's one, all three stages (distance of the whole spread from what happened): {V['all']:+.1%} [95% {V['lo']:+.1%}, {V['hi']:+.1%}], better in {V['better']} of {V['n']} classes\nAmong those who had a season: today's number missed by {V['was']:.2f}, points if he plays by {V['now']:.2f}\n\nTHE RULE: {'PASS' if V['ok'] else 'no pass'}\n\nReport only")
    for s, g in R.groupby("stage", sort=False):
        x = verdict(g); print(f"  {s}: {x['all']:+.1%}; among those who played {x['was']:.2f} to {x['now']:.2f}; everybody's miss by today's number {(g.y - g.now).abs().mean():.2f}"); c = pd.cut(g.plays, [0, .25, .5, .75, 1]); print("    chance of a season, said and came: " + "; ".join(f"{100 * q.plays.mean():.0f}% / {100 * (q.y > 0).mean():.0f}% ({len(q)})" for _, q in g.groupby(c, observed=True)))
