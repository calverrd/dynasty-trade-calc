#!/usr/bin/env python3
"""One scoreboard (Dec 31 2026; a reading: nothing is fit, picked or changed from it). The owner: "Your goal would be to beat adp, [guide A]'s model, and our 2.0 model." Each of our three numbers beside what there is to beat,
on the same men, every class or season by fits that never saw it. All of these classes and seasons have been looked at many times and the forms were chosen on them, so a lead here is a little flattered; the class of 2024 in January isn't.
  Prospects 2.0: draft order; rookie-draft ADP (one-quarterback drafts; crowd_odds/out/rows.csv)
  Rookies 2.0 at the end of the rookie year: draft order; rookie points a game; the redraft price of the next August (year2_price's raw files), which comes seven months later
  Weekly number: the experts' consensus; Sleeper's projection (where_lose's rows, from ~/proj_lab/where/R.pkl)
guide A's scores are private and aren't here.
  `two` (Jan 1 2027, filed before its run): Rookies 2.0 against the plainest model that knows what ours knows, one logistic fit a mark on his draft slot (log) and his points a game as a rookie, each class by a fit without it. Fable: a rival that hasn't seen the rookie
  year can hardly win. It's the headline rival of the locked picks (challenge/score.py `ladder`), so this says beforehand what ours has been worth against it: the order, and the error of the six odds (squared error and log loss). Nothing is picked from it
  `two 4`, `two 8`, `two 12` (the same night, filed before their run): the same after that many of his team's games, both sides knowing only what had happened by then. At the season's end ours is hardly ahead; early on, a few games say little and ours knows how much to trust them, so if the model earns its keep it should be there
usage: PYTHONPATH=~/jan_practice/nonet RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab SL=~/proj_lab/sl REPO=~/proj_lab/repo python3 board.py {models|weekly|two} > NAME.txt"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); ARGS, sys.argv = sys.argv, sys.argv[:1]; sys.path.insert(0, BT)
from stamp import stamp                     # noqa: E402
POS = ("QB", "RB", "WR", "TE")


def row(nm, ours, his): r = against(his, ours, .025); print(f"    {nm:26s} {100 * r['now']:5.1f}   ours ahead by {100 * (r['was'] - r['now']):+5.2f} [95% {-100 * r['hi']:+.2f}, {-100 * r['lo']:+.2f}], in {r['classes'] - r['better'] - same(ours, his)} of {r['classes']} classes")


def same(a, b): c = sorted({k for o in a for k in o}); t = lambda L, k: sum(o[k][0] for o in L if k in o); return sum(abs(t(a, k) - t(b, k)) <= 1e-9 for k in c)


def table(name, S):      # S: {pos: (result, class, {name: score})}, ours first
    ks = list(next(iter(S.values()))[2]); print(f"\n{name}")
    for lab, ps in [("all four", list(S))] + [(p, [p]) for p in S]:
        P = {k: [pairs(np.asarray(S[p][2][k], float), np.asarray(S[p][0], float), np.asarray(S[p][1]), np.ones(len(S[p][0]), bool)) for p in ps] for k in ks}; r = against(P[ks[0]], P[ks[0]]); print(f"  {lab} ({sum(len(S[p][0]) for p in ps)}): ours {100 * r['now']:.1f}"); [row(k, P[ks[0]], P[k]) for k in ks[1:]]


def rookies(at=None):
    """Rookies 2.0's odds at the end of the rookie year, each class of 2011-2022 by fits without it: ceiling/read.py's own lines"""
    out = {}
    for pos, S in F.SPEC.items():
        R, W = G.load(pos); D0, _ = L.frame(pos); keep = pd.MultiIndex.from_frame(D0[["yr", "pick"]]); R, W = (x[(x.yr <= G.LAST) & pd.MultiIndex.from_frame(x[["yr", "pick"]]).isin(keep)].reset_index(drop=True) for x in (R, W)); know = future(pos, R)[1]; pr = A.draft_day(pos, R)
        D = A.season(R, W, S, [0, 4, 8, 12, F.FINAL]); var = A.spread(W, R, S); yr = R.yr.values; O = np.full((len(R), 6), np.nan); K = at or F.FINAL; assert K in (4, 8, 12, F.FINAL); E = D[D.k == K].set_index("i")
        for c in np.unique(yr[~np.isnan(know)]): f, *_ = A.blend(D, pr[c], var, know, yr, S, (c,), pos); q = D[(D.k == K) & (yr[D.i.values] == c)]; O[q.i.values] = f(q, pr[c], True)[0]
        g = ~np.isnan(know); o = np.r_[S["rungs"][0], np.diff(S["rungs"])]; T = R.assign(pos=pos, **{f"o{j + 1}": O[:, j] for j in range(6)}, odds=O @ o, know=know, ppg=(E.pts / E.n.where(E.n > 0)).reindex(range(len(R))).fillna(0).values)[g].reset_index(drop=True); out[pos] = T
    return out


def load():
    global L, A, F, G, LEARN, future, pairs, against
    sys.path[:0] = [os.path.join(BT, d) for d in ("b2s_forms", "rookies_v2", "rookie_qb_two", "prospects_v3", "year2_price")]; sys.argv = ARGS[:1]
    import live_on_b2s as L, ahead as A, forms as F, grade as G; from nextup import LEARN, against, future, pairs


def two():
    load(); sys.path.insert(0, os.path.join(BT, "challenge")); import score as C; AT = int(ARGS[2]) if ARGS[2:] else None; T, S, out = rookies(AT), {}, []
    for p, q in T.items():
        m = list(C.MARKS[p]); assert m == list(F.SPEC[p]["rungs"]); X = np.c_[np.log(q.pick.values.astype(float)), q.ppg.values]; y = q.know.values; yr = q.yr.values; P, Z = (np.full((len(q), 6), np.nan) for _ in "ab")
        for c in np.unique(yr): a, b = yr != c, yr == c; P[b] = np.array(C.ladder(X[a], y[a], X[b], p)).T; Z[b] = np.array(C.ladder(X[a][:, :1], y[a], X[b][:, :1], p)).T
        S[p] = (y, yr, {"ours": q.odds.values, "slot and points a game": P.sum(1), "rookie points a game": q.ppg.values, "draft order": -q.pick.values.astype(float)}); H = (y[:, None] >= np.array(m)[None] - 1e-9).astype(float); O = q[[f"o{j}" for j in range(1, 7)]].values
        f = lambda V: np.clip(V, .005, .995); ll = lambda V: -(H * np.log(f(V)) + (1 - H) * np.log(1 - f(V))).mean(1); out.append(pd.DataFrame(dict(pos=p, yr=yr, **{f"{k}_{w}": v for k, V in (("ours", O), ("plain", P), ("slot", Z)) for w, v in (("sq", ((V - H) ** 2).mean(1)), ("ll", ll(V)))})))
    table(f"Rookies 2.0 {f'after {AT} of his team games' if AT else 'at the end of the rookie year'}, classes 2011-{LEARN}, best two seasons of Years 2-4 (a quarterback's best one)", S); D = pd.concat(out); ys = np.unique(D.yr); g = np.random.default_rng(11); W = g.integers(0, len(ys), (4000, len(ys)))
    print("\nError of the six odds, the average man (lower is better); ours less theirs, 95% range by drawing classes")
    for lab, d in [("all four", D), *((p, D[D.pos == p]) for p in POS)]:
        for w, nm in (("sq", "squared error"), ("ll", "log loss")):
            t = f"  {lab} ({len(d)}) {nm}: ours {d['ours_' + w].mean():.4f}"; n = d.groupby("yr").size().reindex(ys).values
            for k, his in (("plain", "slot and points a game"), ("slot", "slot alone")): e = (d[f"ours_{w}"] - d[f"{k}_{w}"]).groupby(d.yr).sum().reindex(ys).values; r = e[W].sum(1) / n[W].sum(1); t += f" | {his} {d[f'{k}_{w}'].mean():.4f}, {e.sum() / n.sum():+.4f} [{np.quantile(r, .025):+.4f}, {np.quantile(r, .975):+.4f}], better in {(e < 0).sum()} of {len(ys)}"
            print(t)


def models():
    load()
    print("Pairs of one class and position in the right order, in 100, counted by the points between them (a tie is half right)")
    P = pd.read_csv(os.path.join(BT, "crowd_odds", "out", "rows.csv")); table("Prospects 2.0, classes 2011-2023, best two seasons of Years 1-3 (a quarterback's best one)", {p: (q.y.values, q.yr.values, {"ours": q.s_ours.values, "draft order": q.s_draft.values, "rookie-draft ADP": q.s_adp.values}) for p in POS for q in [P[P.pos == p]]})
    T = rookies(); import importlib.util as U; sp = U.spec_from_file_location("price", os.path.join(BT, "year2_price", "lab.py")); Y = U.module_from_spec(sp); sp.loader.exec_module(Y); S = {}
    for p, q in T.items(): lr, seen, _ = Y.listed(q); S[p] = (q.know.values, q.yr.values, {"ours": q.odds.values, "draft order": -q.pick.values.astype(float), "rookie points a game": q.ppg.values, "next August's price": -lr})
    table(f"Rookies 2.0 at the end of the rookie year, classes 2011-{LEARN}, best two seasons of Years 2-4 (a quarterback's best one)", {p: S[p] for p in POS})


def weekly():
    sys.path[:0] = [os.path.join(BT, "proj_dec28")]; sys.argv = ["cons.py", "check"]
    import cons as C; R = pd.read_pickle(os.path.expanduser("~/proj_lab/where/R.pkl")); Q = R[R.ecr.notna()].reset_index(drop=True)
    print(f"Weekly number, 2022-2025, each season by a fit on the seasons before: {len(Q)} player-games with an experts' rank, {len(R)} that Sleeper projected. Close start / sit pairs right, in 100; the usual miss, points a game")
    for lab, D, ks in (("games the experts ranked", Q, (("the experts", "ep"), ("Sleeper", "sl"))), ("every game Sleeper projected", R, (("Sleeper", "sl"),))):
        for p in ("all four", *POS):
            d = D if p == "all four" else D[D.position == p].reset_index(drop=True); txt = []
            for nm, c in ks:
                a, b, n, lo, hi = C.ss(d, "S4", c); m = (d.S4 - d.ppr).abs() - (d[c] - d.ppr).abs(); l, h, _ = C.W25.rng_(m, d); s = m.groupby(d.season).mean(); txt.append(f"{nm}: pairs {100 * a:.1f} v {100 * b:.1f} of {n}; miss {(d.S4 - d.ppr).abs().mean():.2f} v {(d[c] - d.ppr).abs().mean():.2f} [{l:+.3f}, {h:+.3f}], {(s < 0).sum()} of {len(s)} seasons")
            print(f"  {lab}, {p} ({len(d)}) | " + " | ".join(txt))


if __name__ == "__main__": print(stamp(__file__, os.path.basename(__file__))); {"models": models, "weekly": weekly, "two": two}[ARGS[1]]()
