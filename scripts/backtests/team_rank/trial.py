"""J82's trial, dealt by man (Fable's way, Dec 30): who is who is shuffled among the men, so no form knows anything, but the same man's same seasons still sit in all 90 leagues of a summer and, for dynasty, in neighbouring
summers, as in the real run. Dealing results among a league's teams (rank.py --shuffle) treats those leagues as separate draws and makes the bar look 1.5 to 3 times too low. No undealt result is computed or printed.
  python trial.py TRADE_LAB RAW PRED dyn|ros DEALS [once]      once: one shuffle for every summer (how often luck gets through); else each summer its own, among that summer's men (how big a lead has to be)
Points 1 to 3 of the rule only: point 4 needs the even leagues too and can only fail more."""
import json, subprocess, sys, time

import numpy as np
import pandas as pd

import rank as X

G, J = X.G, X.J


def leagues(k, y, m, W):
    pos = np.array([J.POS.index(p) for p in m.pos], np.int32)
    for s in range(X.SEEDS): yield pos, [np.asarray(t) for t in X.uneven(m, J.LG[k], f"p{J.FMT[k].replace('x', '')}", 8300 + 1000 * y + 100 * X.KINDS.index(k) + s, X.WORLDS["uneven"])]


def build(lab, raw, pred, part):
    """the deciding leagues with what each form says of their teams; no result yet"""
    S = J.Seasons(raw); D = pd.read_csv(f"{lab}/prices.csv"); B, Ws, on, P = [], {}, None, None
    if part == "ros": on, P = X.games(raw), pd.read_pickle(f"{pred}/ros.pkl")
    for k in X.RULE:
        W = Ws[k] = G.Weekly(S, J.LG[k]); rates = X.rates(P, J.LG[k]) if part == "ros" else None
        for y in X.YEARS:
            m, val = X.summer(lab, D, k, y); ids = m.id.values; cuts = [] if part == "dyn" else [(c, *X.known(rates[(y, c)], ids, on, y)) for c in X.CUTS]
            for pos, teams in leagues(k, y, m, W):
                L = dict(teams=teams, pos=pos, age=np.round(m.age.values.astype(float), 1), sl=W.sl)
                B.append(dict(k=k, y=y, ids=ids, pos=pos, teams=teams, f=X.dynasty(L, val) if part == "dyn" else [(c, X.ros(L, F, plays, c), by) for c, F, plays, by in cuts]))
    return B, Ws


def main(lab, raw, pred, part, N, once=False):
    t0 = time.time(); N = int(N); B, Ws = build(lab, raw, pred, part); looks = X.LOOKS[part]; names = list(X.DYN if part == "dyn" else X.ROSN); g = np.random.default_rng(8282); Z = (np.zeros(G.WEEKS), np.zeros(G.WEEKS, np.uint8))
    men = {y: sorted({i for b in B if b["y"] == y for i in b["ids"]}) for y in X.YEARS}; every = sorted({i for u in men.values() for i in u}); bars, leads, wins = [], [], []
    for _ in range(N):
        one = dict(zip(every, g.permutation(every))); who = {y: one if once else dict(zip(u, g.permutation(u))) for y, u in men.items()}; acc = {n: {k: {y: [] for y in X.YEARS} for k in X.RULE} for n in names}; memo = {}
        for b in B:
            k, y, w, W = b["k"], b["y"], who[b["y"]], Ws[b["k"]]
            if part == "dyn":
                real = [sum(W.points([(w[b["ids"][i]], int(b["pos"][i])) for i in t], q) for q in range(y, y + X.LONG)) for t in b["teams"]]; [acc[n][k][y].append(X.rho(b["f"][n], real)) for n in names]; continue
            if (k, y) not in memo: memo[(k, y)] = tuple(np.stack([W.m.get((w[i], y), Z)[q] for i in b["ids"]]) for q in (0, 1))
            for c, f, by in b["f"]:      # the dealt man brings his own rating: the lineups are his, the forms know nothing
                r = dict(zip(b["ids"], by)); real = [X.rest(b["pos"], t, np.array([r.get(w[i], 0.) for i in b["ids"]]), *memo[(k, y)], c, W.sl, W.rep[y])[0] for t in b["teams"]]; [acc[n][k][y].append(X.rho(f[n], real)) for n in names]
        T = {n: {k: np.array([np.mean(v) for v in q.values()]) for k, q in a.items()} for n, a in acc.items()}; v = [X.verdict(np.mean([T[a][k] - T[o][k] for k in X.RULE], 0), {k: float((T[a][k] - T[o][k]).mean()) for k in X.RULE}, len(looks), X.WIDER[part]) for a, o in looks]; bars.append([q["bar"] for q in v]); leads.append([q["mean"] for q in v]); wins.append([q["passes"] for q in v])
    print(f"stamp: team_rank/trial.py, commit {subprocess.run(['git', '-C', X.HERE, 'log', '-1', '--format=%h'], capture_output=True, text=True).stdout.strip()}, predictions {X.sha(f'{pred}/ros.pkl')[:12]}, {part}, {len(B)} leagues of {len(X.YEARS)} summers, {len(every)} men, {N} deals by man ({'one shuffle for every summer' if once else 'each summer its own shuffle'}); {time.time() - t0:.0f} seconds")
    for (a, o), b, l, w in zip(looks, np.array(bars).T, np.array(leads).T, np.array(wins).T): print(f"  {a} over {o}: has to lead by {np.median(b):.3f} (middle deal; 10% to 90%: {np.percentile(b, 10):.3f} to {np.percentile(b, 90):.3f}); leads by {l.mean():+.4f} on average, sd {l.std():.3f}; passes points 1 to 3 in {int(w.sum())} of {N}")


if __name__ == "__main__": main(*sys.argv[1:6], once="once" in sys.argv[6:])
