#!/usr/bin/env python3
"""J140: Rookies 2.0 at the end of the rookie year, averaged half and half with the plainest model there is, one logistic fit a mark on his draft slot and his points a game (PLAN.md).
usage: PYTHONPATH=~/jan_practice/nonet RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab python3 lab.py --trial     made-up results only; prints nothing of the real ones
       ... python3 lab.py > out/run.txt      the one run"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; sys.path[:0] = [BT, os.path.join(BT, "scoreboard"), os.path.join(BT, "challenge")]
from stamp import stamp                     # noqa: E402
POS = ("QB", "RB", "WR", "TE"); HALF, FLOOR, DRAWS, WORSE = .5, .002, 4000, .02


def men():
    """each rookie of 2011-2022, his six odds from ours and from the two-number model, both by fits without his class; his result"""
    import board as B, score as C; B.load(); out = []
    for p, q in B.rookies().items():
        X = np.c_[np.log(q.pick.values.astype(float)), q.ppg.values]; y, yr = q.know.values, q.yr.values; P = np.full((len(q), 6), np.nan)
        for c in np.unique(yr): a, b = yr != c, yr == c; P[b] = np.array(C.ladder(X[a], y[a], X[b], p)).T
        out.append(pd.DataFrame(dict(pos=p, yr=yr, y=y, pick=q.pick.values, ppg=q.ppg.values, **{f"a{j}": q[f"o{j + 1}"].values for j in range(6)}, **{f"b{j}": P[:, j] for j in range(6)})))
    return pd.concat(out, ignore_index=True)


l = lambda p: np.log(np.clip(p, FLOOR, 1 - FLOOR) / (1 - np.clip(p, FLOOR, 1 - FLOOR))); mix = lambda a, b: 1 / (1 + np.exp(-(HALF * l(a) + (1 - HALF) * l(b))))


def score(R, y):
    import score as C; from nextup import pairs; M = {p: np.array(list(C.MARKS[p]), float) for p in POS}; A, B = R[[f"a{j}" for j in range(6)]].values, R[[f"b{j}" for j in range(6)]].values; V = dict(ours=A, plain=B, both=mix(A, B)); H = y[:, None] >= np.array([M[p] for p in R.pos]) - 1e-9; W = np.array([np.diff([0, *M[p]]) for p in R.pos])
    E = {k: ((v - H) ** 2).mean(1) for k, v in V.items()}; S = {k: (v * W).sum(1) for k, v in V.items()}; return E, S, {k: [pairs(s[(R.pos == p).values], y[(R.pos == p).values], R.yr.values[(R.pos == p).values], np.ones(int((R.pos == p).sum()), bool)) for p in POS] for k, s in S.items()}


def verdict(R, y, boot=DRAWS):
    from nextup import against; E, S, O = score(R, y); ys = np.unique(R.yr); n = len(ys); W = np.random.default_rng(140).multinomial(n, np.full(n, 1 / n), boot).astype(float); out = {}
    for k in ("ours", "plain"):
        G = {p: np.array([[E[k][(R.pos == p) & (R.yr == c)].sum(), E["both"][(R.pos == p) & (R.yr == c)].sum()] for c in ys]) for p in POS}; f = lambda w: np.mean([(w @ g[:, 1]) / (w @ g[:, 0]) - 1 for g in G.values()], axis=0); r = f(W) if boot else [0.]
        out[k] = dict(all=float(f(np.ones(n))), lo=np.quantile(r, .025), hi=np.quantile(r, .975), each={p: float(g[:, 1].sum() / g[:, 0].sum() - 1) for p, g in G.items()}, better=int((np.mean([g[:, 1] / g[:, 0].mean() - g[:, 0] / g[:, 0].mean() for g in G.values()], axis=0) < 0).sum()), order=against(O["both"], O[k], .05))
    e = all(x["all"] < 0 for x in out.values()) and max(out["ours"]["each"].values()) <= WORSE; o = all(x["order"]["now"] > x["order"]["was"] for x in out.values()); return out, e, o


def trial(R, n=400):
    """results dealt from the average, from ours alone, or from the two-number model alone, on the real men and their real odds (nothing is refit, so the sides are as good as they'll ever be)"""
    import score as C; g = np.random.default_rng(5); A, B = R[[f"a{j}" for j in range(6)]].values, R[[f"b{j}" for j in range(6)]].values; M = np.array([list(C.MARKS[p]) for p in R.pos], float); print(f"the average moves {(np.abs(mix(A, B) - A).max(1) > .01).mean():.0%} of the men's odds by more than a point; ours and the plain one at the third mark: r = {np.corrcoef(A[:, 2], B[:, 2])[0, 1]:.3f}")
    for nm, P in (("the average", mix(A, B)), ("ours", A), ("the two-number model", B)):
        P = np.minimum.accumulate(P, 1); V = []
        for _ in range(n): u = g.random(len(R)); j = (P > u[:, None]).sum(1); y = np.where(j > 0, M[np.arange(len(R)), np.clip(j - 1, 0, 5)] + 2 * g.random(len(R)), M[:, 0] * np.clip(1 - (u - P[:, 0]) / (1 - P[:, 0]), 0, .999)); V.append(verdict(R, y, 0))
        print(f"results from {nm}: passes {np.mean([a and b for _, a, b in V]):.0%} (error {np.mean([a for _, a, _ in V]):.0%}, order {np.mean([b for *_, b in V]):.0%}); middle change in error against ours {np.median([v['ours']['all'] for v, *_ in V]):+.3f}, in order {100 * np.median([v['ours']['order']['now'] - v['ours']['order']['was'] for v, *_ in V]):+.2f}", flush=True)


if __name__ == "__main__":
    print(stamp(__file__)); R = men(); assert R.notna().all().all() and len(R) == 939
    if ARGS == ["--trial"]: trial(R.drop(columns="y")); sys.exit()
    out, e, o = verdict(R, R.y.values); print(f"Rookies 2.0 at the end of the rookie year, half and half with the two-number model. Classes 2011-2022 ({R.yr.nunique()}), each by fits without it; {len(R)} rookies ({', '.join(f'{p} {(R.pos == p).sum()}' for p in POS)}). Result: best two of Years 2-4 averaged (a quarterback's best one)")
    for k, nm in (("ours", "Rookies 2.0"), ("plain", "the two-number model")): x = out[k]; r = x["order"]; print(f"against {nm}: error {x['all']:+.1%} [{x['lo']:+.1%}, {x['hi']:+.1%}], better in {x['better']} of 12; " + ", ".join(f"{p} {v:+.1%}" for p, v in x["each"].items()) + f" | order {100 * r['was']:.1f} -> {100 * r['now']:.1f}, {100 * (r['now'] - r['was']):+.2f} [90% {100 * r['lo']:+.2f}, {100 * r['hi']:+.2f}]")
    print(f"THE RULES: error {'passes' if e else 'fails'}, order {'passes' if o else 'fails'}: {'PASS' if e and o else 'no pass'}{', shown' if e and o and out['ours']['hi'] < 0 else ''}")
