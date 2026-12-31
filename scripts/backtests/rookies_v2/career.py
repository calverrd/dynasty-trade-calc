"""The career number: the chance of a hit season (8+ games in any week, at the mark) at any point of his career. Shared by grade.py, current.py and career_test.py (PLAN.md, Amendment 3).

    chance = this season becomes one  +  it doesn't, times the chance a later one does

THIS SEASON (`season`). What he has scored is known, so only the team games left are open, Week 18 included. Does he play each of them? A chance worked out from whether he played the last one and the share he has played, on every rookie game
of the other classes. How many points? His points a game so far, pulled toward what his draft-day odds say by as many games as the spread of the data asks for; each game's spread grows with his average, and a short record is less sure of the average.
Every number of games he could still play is counted. A finished season is known: 1 or 0.
A LATER ONE (`later`). An ordinary logistic on draft-day odds and points shown, fit on classes to LAST whose rookie year wasn't one: later classes haven't had the time.
Until Amendment 3 the number was that logistic on everyone, which doesn't know a season is about to end as a hit.
"""
from math import erf, sqrt
import numpy as np, pandas as pd
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "predraft"))
import forms as F
from seasons import SIX
NEED = 8; LAST = SIX      # NUMBERS.md N170: the live page's season rule. N171: the newest class with time for a career number


def states(R, W, S, ks):
    """forms.after for each game, plus what the season's end needs: the spread of his points over the games he played, whether he played the last one, and the team games left with Week 18 in"""
    out = {}
    for k in ks: A = out[k] = F.after(R, W, k, S); w = W if k == F.FINAL else W[W.k <= k]; key = pd.MultiIndex.from_frame(A[["yr", "pick"]]); A["pvar"] = F.after(R, W, k, {**S, "how": "played"})["var"].values; A["last"] = w.groupby(["yr", "pick"]).box.last().reindex(key).eq("P").values * 1.0; A["open"] = (16 + (A.yr >= 2021) - A.tg).clip(lower=0).astype(int)
    return out


def moves(W, first=4):
    """every rookie's team games in a row, from his 4th: did he play the last one, the share he has played, does he play the next?"""
    w = W.sort_values(["yr", "pick", "k"]); p = (w.box == "P") * 1.0; g = p.groupby([w.yr, w.pick]); D = pd.DataFrame(dict(yr=w.yr, k=w.k, last=p, share=g.cumsum() / w.k, next=g.shift(-1))); return D[(D.k >= first) & D.next.notna()]


def season(T, Q, S, M):
    """the chance this season ends at the mark over 8+ games. T: the other classes at the same game, M: their moves"""
    one = lambda A: np.column_stack([np.ones(len(A)), A.prior.values]); n = T.gP.values.astype(float); m = n >= 4; x = T.pts.values / np.maximum(n, 1); fit = lambda q: np.linalg.lstsq(one(T)[q] * np.sqrt(n[q])[:, None], x[q] * np.sqrt(n[q]), rcond=None)[0]
    v = T.pvar.values; ok = m & ~np.isnan(v); s2 = np.average(v[ok], weights=n[ok]); grow = (v[ok] * n[ok]).sum() / (x[ok] * n[ok]).sum()      # a game's spread (variance) for each point of his average
    pull = s2 / max(np.average((x[m] - one(T)[m] @ fit(m)) ** 2, weights=n[m]) - s2 * m.sum() / n[m].sum(), .5); g, pts = Q.gP.values.astype(float), Q.pts.values.astype(float); mean = np.maximum((pts + pull * np.maximum(one(Q) @ fit(n > 0), 0)) / (g + pull), .1)
    X = lambda last, share: np.column_stack([last, share, last * share]); play = F.chance(X(M["last"].values, M.share.values), M.next.values.astype(int)); share = g / Q.tg.clip(lower=1).values; stay, back = play(X(np.ones(len(Q)), share)), play(X(np.zeros(len(Q)), share)); mark = S["head"] - 1e-9; out = np.zeros(len(Q))
    for i, (left, last) in enumerate(zip(Q.open.values, Q["last"].values)):
        D = {(int(last), 0): 1.0}      # (played the last one, games played from here on): the chance
        for _ in range(left):
            N = {}
            for (s, b), c in D.items(): p = stay[i] if s else back[i]; N[(1, b + 1)] = N.get((1, b + 1), 0) + c * p; N[(0, b)] = N.get((0, b), 0) + c * (1 - p)
            D = N
        for (_, b), c in D.items():
            if g[i] + b < NEED: continue
            need = mark * (g[i] + b) - pts[i]; out[i] += c * ((need <= 0) if b == 0 else .5 * (1 - erf((need - b * mean[i]) / sqrt(2 * grow * mean[i] * (b + b * b / (g[i] + pull))))))
    return out


def career(S, M):
    """{"career": his odds of a hit season ever, "season": this one, "later": a later one if this isn't}"""
    h = S["head"] - 1e-9
    def f(T, Q):
        a, b = F.shown(T, Q, S); known = Q.left.values.max() == 0 and not Q.l1.isna().any(); q = (Q.l1.values >= h) * 1.0 if known else season(T, Q, S, M[M.yr.isin(T.yr.unique())]); t = (T.yr.values <= LAST) & ~(T.l1.values >= h)
        later = F.chance(np.column_stack([T.prior.values, a])[t], (T.best_any.values[t] >= h).astype(int), .3)(np.column_stack([Q.prior.values, b])); return {"career": (q + (1 - q) * later)[:, None], "season": q[:, None], "later": later[:, None]}
    return f
