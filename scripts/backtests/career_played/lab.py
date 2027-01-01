"""J133: the career odds on Rookies 2.0 during a season, told whether he has played. PLAN.md has the plan and the pass rule.

    python3 lab.py --selftest          # made-up results only
    python3 lab.py > out/run.txt       # once
"""
import os, sys, warnings
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); sys.path[:0] = [BT, os.path.join(BT, "rookies_v2")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import forms as F, grade as G; from career import LAST, moves, season, states; sys.argv = ARGS
from stamp import stamp
FROM = 4      # the page shows a career number from 4 games played on (N173); the new input is the same line
KS = list(range(4, 16)) + [F.FINAL]; WORSE = .002


def base(pos):
    """(fullbacks are out, as in Prospects 2.0 since J109) everything that doesn't change between the two forms: each man at each game, and the chance that this season itself is the one"""
    S = F.SPEC[pos]; R, W = G.load(pos); D, _ = G.LB.frame(pos); keep = pd.MultiIndex.from_frame(D[["yr", "pick"]]); R, W = (x[(x.yr <= G.LAST) & pd.MultiIndex.from_frame(x[["yr", "pick"]]).isin(keep)].reset_index(drop=True) for x in (R, W)); pr = G.draft_day(pos, R); M = moves(W); A = states(R, W, S, KS); h = S["head"] - 1e-9; out = []
    for c in [y for y in sorted(R.yr.unique()) if y <= LAST]:
        for k in KS:
            B = A[k].assign(prior=pr[c]); m = (B.yr == c).values; T, Q = B[~m], B[m]; a, b = F.shown(T, Q, S); known = Q.left.values.max() == 0 and not Q.l1.isna().any(); q = (Q.l1.values >= h) * 1. if known else season(T, Q, S, M[M.yr.isin(T.yr.unique())]); t = (T.yr.values <= LAST) & ~(T.l1.values >= h); iT, iQ = np.where(~m)[0][t], np.where(m)[0]
            out.append(dict(c=c, k=k, T=np.column_stack([T.prior.values, a])[t], Q=np.column_stack([Q.prior.values, b]), onT=(T.gP.values[t] >= FROM) * 1., onQ=(Q.gP.values >= FROM) * 1., q=q, iT=iT, iQ=iQ))
    return pos, R, out


def odds(Z, best, h, new):
    """his odds of a hit season ever, each class by fits without it. new: the fit also knows whether he has played 4 games"""
    o = []
    for z in Z:
        y = (best[z["iT"]] >= h).astype(int); X, Y = (np.column_stack([z["T"], z["onT"]]), np.column_stack([z["Q"], z["onQ"]])) if new else (z["T"], z["Q"]); later = F.chance(X, y, .3)(Y); o.append(pd.DataFrame(dict(yr=z["c"], k=z["k"], i=z["iQ"], on=z["onQ"] > 0, p=z["q"] + (1 - z["q"]) * later, y=(best[z["iQ"]] >= h) * 1.)))
    return pd.concat(o, ignore_index=True)


def read(D, best=None):
    """the men who have a career number on the page (4+ games played), each counting once: error, and the odds added up against how many did"""
    o = {}
    for pos, (R, Z) in D.items():
        h = F.SPEC[pos]["head"] - 1e-9; b = R.best_any.values.astype(float) if best is None else best[pos]; a, n = odds(Z, b, h, False), odds(Z, b, h, True); g = a.on.values; d = a[g].assign(was=F.ll(a.y.values, a.p.values)[g], now=F.ll(a.y.values, n.p.values)[g], pn=n.p.values[g]); d["w"] = 1 / d.groupby("i").i.transform("size"); o[pos] = d
    return o


def verdict(O):
    d = pd.concat([x.assign(pos=p) for p, x in O.items()], ignore_index=True); e = {p: float((x.w * (x.now - x.was)).sum() / x.w.sum()) for p, x in O.items()}; g = d.assign(z=d.w * (d.now - d.was)).groupby("yr")[["z", "w"]].sum().values; i = np.random.default_rng(133).integers(0, len(g), (20000, len(g))); s = g[i, 0].sum(1) / g[i, 1].sum(1)
    did, a, b = (d.w * d.y).sum(), (d.w * d.p).sum(), (d.w * d.pn).sum(); all_ = float((d.w * (d.now - d.was)).sum() / d.w.sum()); return dict(all=all_, lo=float(np.quantile(s, .025)), hi=float(np.quantile(s, .975)), better=int((g[:, 0] < 0).sum()), n=len(g), each=e, did=did, a=a, b=b, ok=bool(all_ < 0 and abs(b - did) <= abs(a - did) / 2 and max(e.values()) <= WORSE))


def load():
    with ProcessPoolExecutor(4) as ex: return {p: (R, Z) for p, R, Z in ex.map(base, F.SPEC)}


def selftest(n=40):
    """'nothing': careers drawn from today's odds at the season's end (playing tells it nothing more: it must rarely pass). 'playing': the same, but a man who got on the field is likelier than his odds say and one who didn't less (it should pass)"""
    D = load(); rng = np.random.default_rng(4); P = {}
    for p, (R, Z) in D.items(): a = odds(Z, R.best_any.values.astype(float), F.SPEC[p]["head"] - 1e-9, False); a = a[a.k == 8].set_index("i"); P[p] = a
    for k in ("nothing", "playing"):
        V = []
        for _ in range(n):
            B = {}
            for p, (R, Z) in D.items(): a = P[p]; q = F.lgt(a.p.values) + (0 if k == "nothing" else np.where(a.on, .35, -.9)); b = R.best_any.values.astype(float).copy(); b[a.index.values] = np.where(rng.random(len(a)) < F.sig(q), 25., 0.); B[p] = b
            V.append(verdict(read(D, B)))
        print(f"world '{k}': passes {sum(v['ok'] for v in V)} of {n}; middle change in error {np.median([v['all'] for v in V]):+.4f}; odds added up / did {np.median([v['a'] / v['did'] for v in V]):.2f} before, {np.median([v['b'] / v['did'] for v in V]):.2f} after", flush=True)


if __name__ == "__main__":
    print(stamp(__file__))
    if "--selftest" in sys.argv: selftest(); sys.exit()
    D = load(); O = read(D); V = verdict(O); say = lambda p: f"{F.SPEC[p]['head']}+"
    print(f"Rookies 2.0's career odds at the hit mark, rookies of 2011-{LAST} who had played {FROM}+ games, after team games 4 to 15 and at the season's end; each man counts once, each class by fits that never saw it\n")
    for p, x in O.items(): print(f"  {p} {say(p)}: {x.i.nunique()} rookies; error {(x.w * x.was).sum() / x.w.sum():.4f} to {(x.w * x.now).sum() / x.w.sum():.4f} ({V['each'][p]:+.4f}); the odds add up to {(x.w * x.p).sum():.1f} of them before, {(x.w * x.pn).sum():.1f} after, {(x.w * x.y).sum():.0f} did")
    print(f"  all: error {V['all']:+.4f} [95% {V['lo']:+.4f}, {V['hi']:+.4f}], better in {V['better']} of {V['n']} classes; add up to {V['a']:.1f} before, {V['b']:.1f} after, {V['did']:.0f} did\n\nTHE RULE: {'PASS' if V['ok'] else 'no pass'}")
    d = pd.concat(O.values()); print("\nReport only, said and came")
    for n, c in (("before", "p"), ("after", "pn")): q = pd.cut(d[c], [0, .1, .25, .5, .75, 1]); print(f"  {n}: " + "; ".join(f"{100 * np.average(x[c], weights=x.w):.0f}% / {100 * np.average(x.y, weights=x.w):.0f}% ({x.i.nunique()})" for _, x in d.groupby(q, observed=True)))
