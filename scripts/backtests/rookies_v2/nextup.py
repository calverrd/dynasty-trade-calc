"""What's next (PLAN.md, Amendment 5): the points a game a receiver, back or tight end is expected to average over Years 2 and 3. A second way to sort the tab. No odds, tier or projection uses it.

    python3 nextup.py      # the past classes and the test: <pos>_next.csv, nextup.txt, nextup.json. This season's and last season's rookies: current.py, with this same function, so the Tuesday job covers them

A straight line on two things: his draft-day odds, and his points a game pulled toward them (forms.shown, what the tab's odds already use). It is fit to the average of Years 2 and 3, where a year that doesn't count is a 0.
The form comes from scripts/backtests/rookies_v5 (branch swarm/dec-updates), where it was tested at the end of the rookie year. Here: does it also hold up during the season?
Classes 2011-2023 only, each by a fit without it. Quarterbacks have none: their order did worse with it.
"""
import json, os, sys, warnings
import numpy as np, pandas as pd
import forms as F, grade as G
from ladder import SHOWS
warnings.filterwarnings("ignore"); HERE = G.HERE; POS = ("WR", "RB", "TE")
GAMES = 2      # NUMBERS.md N248: rookie games before he has a number, the rule the odds' grades use


def points(T, Q, S):
    """expected points a game over Years 2 and 3 for the rookies in Q, learned on T. T.nx: the average of Years 2 and 3"""
    a, b = F.shown(T, Q, S); m = T.gP.values >= GAMES; v = F.line(np.column_stack([T.prior.values, a])[m], T.nx.values[m].astype(float))(np.column_stack([Q.prior.values, b])); return np.where(Q.gP.values >= GAMES, np.maximum(v, 0), np.nan)


def pairs(score, real, yr, use):
    """two rookies of one class at a time: is the one who did better ranked higher? Each pair counts by the points between them; a tie is half right. {class: (right, all)}"""
    o = {}
    for c in np.unique(yr[use]): i = use & (yr == c); s, f = score[i], real[i]; a, b = np.triu_indices(i.sum(), 1); w = np.abs(f[a] - f[b]); o[c] = (float((w * (.5 + .5 * np.sign(s[a] - s[b]) * np.sign(f[a] - f[b]))).sum()), float(w.sum()))
    return o


def against(new, old, a=.05):
    """share of pairs right, old and new, and the 90% range of the difference by redrawing classes. new, old: lists of pairs(), one a game, added up class by class"""
    c = sorted({k for o in old for k in o}); add = lambda L: np.array([[sum(o[k][j] for o in L if k in o) for j in (0, 1)] for k in c]); n, o = add(new), add(old); i = np.random.default_rng(11).integers(0, len(c), (20000, len(c))); g = (n[i, 0] - o[i, 0]).sum(1) / o[i, 1].sum(1); r = lambda x: round(float(x), 4)
    return dict(was=r(o[:, 0].sum() / o[:, 1].sum()), now=r(n[:, 0].sum() / n[:, 1].sum()), lo=r(np.quantile(g, a)), hi=r(np.quantile(g, 1 - a)), better=int((n[:, 0] - o[:, 0] > 1e-9).sum()), classes=len(c))


def main():
    L, OUT = [], {}
    def say(s): print(s, flush=True); L.append(s)
    for pos in POS:
        S = F.SPEC[pos]; R, W = G.load(pos); P = R[R.yr <= G.LAST].reset_index(drop=True); w = W[W.yr <= G.LAST]; P["nx"] = (P.y2 + P.y3) / 2; pr = G.draft_day(pos, P); P["prior"] = [pr[c][i] for i, c in enumerate(P.yr)]; yr, real = P.yr.values, P.nx.values
        D = P[["yr", "pick"]].merge(pd.read_csv(os.path.join(HERE, f"{pos.lower()}_odds.csv")), on=["yr", "pick"], how="left", validate="1:1"); m = SHOWS[pos]; tab = lambda k: D[f"{m}{S['head']}" if k == F.FINAL else f"{m}_g{k}"].values.astype(float); T = P[["name", "yr", "pick"]].copy(); new, old = {}, {}
        for k in G.KS:
            A = F.after(P, w, k, S); v = F.held(A, lambda T_, Q_: {"v": points(T_, Q_, S)[:, None]}, pr)["v"][:, 0]; use = (A.gP >= GAMES).values & ~np.isnan(tab(k)); assert not np.isnan(v[use]).any(); assert (np.argsort(v[use]) != np.argsort(tab(k)[use])).any(), "the two orders are the same"
            new[k], old[k] = pairs(v, real, yr, use), pairs(tab(k), real, yr, use)
            if k == F.FINAL: T["ny"] = np.round(v, 4); n = int(use.sum()); coin, best = (against([pairs(x, real, yr, use)], [old[k]])["now"] for x in (np.random.default_rng(0).normal(size=len(yr)), real)); assert abs(coin - .5) < .1 and best == 1; miss = float(np.abs(v - real)[use].mean()); bias = float((v - real)[use].mean())
        end, mid, last = against([new[F.FINAL]], [old[F.FINAL]]), against([new[k] for k in G.KS[:-1]], [old[k] for k in G.KS[:-1]]), against([new[k] for k in range(12, 16)], [old[k] for k in range(12, 16)]); ok = mid["now"] > mid["was"] and last["now"] > last["was"] and mid["lo"] > -.01      # PLAN.md, Amendment 5; NUMBERS.md N248
        f = lambda z: f"{z['was']:.1%} -> {z['now']:.1%} ({z['now'] - z['was']:+.1%} [90% {z['lo']:+.1%}, {z['hi']:+.1%}]), better in {z['better']} of {z['classes']} classes"
        say(f"\n==== {pos}: {n} rookies with {GAMES}+ games, classes {yr.min()}-{yr.max()}, each held out ====\n  the end of the rookie year: {f(end)}; its number is off by {miss:.1f} points a game on average, {bias:+.2f} too high\n  after team games 4-15: {f(mid)}\n  after team games 12-15: {f(last)}\n  by game: " + "; ".join(f"{k} {against([new[k]], [old[k]])['now'] - against([new[k]], [old[k]])['was']:+.1%}" for k in G.KS[:-1]) + f"\n  => {'SHOWN during the season' if ok else 'NOT SHOWN until his rookie year is over'}")
        OUT[pos] = dict(n=n, end=end, season=mid, late=last, miss=round(miss, 2), during=bool(ok)); T.to_csv(os.path.join(HERE, f"{pos.lower()}_next.csv"), index=False)
    json.dump(OUT, open(os.path.join(HERE, "nextup.json"), "w"), indent=1); open(os.path.join(HERE, "nextup.txt"), "w").write("PLAN.md Amendment 5. python3 nextup.py. Share of pairs of rookies in a class put in the right order, each pair counted by the points between them: the tab's odds -> What's next. Graded on the average of Years 2 and 3\n" + "\n".join(L) + "\n")


if __name__ == "__main__": main()
