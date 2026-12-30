"""J71, look 4: how many real drafts make a price real enough for the tested list. PLAN.md, "Look 4", has the rule.
  python look4.py RAW DRAFTS.json FPECR.parquet      -> out/look4.txt"""
import json, os, sys
from multiprocessing import get_context

import numpy as np

import look3 as M
N, J, K, say, CLS, C13 = M.N, M.J, M.K, M.say, M.CLS, M.C13
KS = (1, 2, 3, 5, 8, 12); TRIES = 60; NIGHT = {"superflex": "1/2", "oneqb": "1/2+room"}


def slots(L, q, y, idx):
    got = [L.ids.get((y, p[1])) for p in sorted(q["picks"])]; k = [i for i in got if i is not None]
    if len(k) < .75 * len(q["picks"]): return None
    at = {i: s + 1 for s, i in enumerate(k)}; return np.array([at.get(i, 0) for i in idx], float), len(k)


def errors(L, DR):
    """the miss, in places over the real first 36, of an average of k drafts (geometric mean pick, not taken = 1.25 x the draft's length, as rookie_adp.py) against the order of the drafts left out"""
    r = np.random.default_rng(3); out = {k: [] for k in KS}; used = {}
    for y in CLS:
        idx = list(L.D.index[L.D.yr == y]); S = [s for q in DR if q["season"] == y and q["sf"] and N.usable(q) for s in [slots(L, q, y, idx)] if s]; used[y] = len(S); G = np.array([np.where(v > 0, np.log(np.maximum(v, 1)), np.log(1.25 * n)) for v, n in S]); W = np.array([np.where(v > 0, v, n + 1) for v, n in S])
        for k in KS:
            if len(S) < k + 15: continue
            e = []
            for _ in range(TRIES):
                p = r.permutation(len(S)); a, b = p[:k], p[k:]; t = np.lexsort((W[b].mean(0), np.median(W[b], 0))); rt = np.empty(len(t)); rt[t] = np.arange(1, len(t) + 1); g = np.argsort(G[a].mean(0), kind="stable"); rg = np.empty(len(g)); rg[g] = np.arange(1, len(g) + 1); q = rt <= N.TOP; e.append(np.abs(rg - rt)[q].mean())
            out[k].append((y, np.mean(e)))
    return out, used


def _one(a):
    k, c, sd = a; l, fmt, R, o, b, E, y = M._G[(k, c)]; r = np.random.default_rng([c, ord(k), int(sd * 1e4)]); pl = np.arange(1, len(o) + 1); sp = (sd ** 2 + (M.ROOM[1] * np.pi / 3 ** .5) ** 2) ** .5; out = []
    for _ in range(20 if sd else 1): lp = np.log(K.wrong(pl, sd, r) if sd else pl); n = 300 if sd else 6000; out.append([M.haul(l, R, np.log(pl), E[0], y, b, 1., 0, sp, n)] + [M.haul(l, R, lp, E[0], y, b, *M.FORMS[f], sp, n) for f in M.FORMS])
    return k, c, sd, np.mean(out, axis=0)


if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    N.selftest(); raw, dj, fp = sys.argv[1:]; say(N.stamp(__file__)); L = J.Lab(raw, 2025); J.load_ids(L, raw); DR = json.load(open(dj))["drafts"]; e, used = errors(L, DR); n = [int((L.D.yr == y).sum()) for y in C13]
    miss = {k: float(np.mean([v for _, v in e[k]])) for k in KS}; assert all(miss[a] > miss[b] for a, b in zip(KS, KS[1:])), miss      # more drafts, a smaller miss
    sp = {k: K.spread_for(miss[k], n) for k in KS}; say("superflex drafts begun within 3 days: " + ", ".join(f"{y} {v}" for y, v in used.items())); say("The miss of k drafts' average, places over the real first 36: " + "; ".join(f"{k}: {miss[k]:.2f} (spread {sp[k]:.2f}, {len(e[k])} classes)" for k in KS))
    M.DRAWS = 1; M.sims.__globals__["say"] = lambda s="": None; M.sims(L, {"sf": sp[12], "1qb": sp[12]}); jobs = [(k, c, s) for k in J.LEAGUES for c in C13 for s in [0.] + [sp[x] for x in (3, 5, 8, 12)]]
    with get_context("fork").Pool(4) as p: res = {(k, s, c): m for k, c, s, m in p.map(_one, jobs, chunksize=4)}
    say("\nThe list on a price that wrong, % over the room, classes 2011-2023, 20 draws a class"); F_ = list(M.FORMS); good = {}
    for kind, ls in J.PAIRS.items():
        g = lambda f, s: float(np.mean([np.mean([100 * (res[(k, s, c)][1 + F_.index(f)] - res[(k, s, c)][0]) / np.mean([res[(k, s, z)][0] for z in C13]) for k in ls]) for c in C13])); full = g("3/4", 0.); say(f"  {kind}, the real price: 3/4 {full:+.1f}%, the night's form ({NIGHT[kind]}) {g(NIGHT[kind], 0.):+.1f}%")
        for k in (3, 5, 8, 12): a, b = g("3/4", sp[k]), g(NIGHT[kind], sp[k]); good.setdefault(k, []).append(a >= full / 2); say(f"    {k} drafts: 3/4 {a:+.1f}%, the night's form {b:+.1f}%{'' if a >= full / 2 else '  (3/4 keeps under half of its gain)'}")
    k = next((k for k in (3, 5, 8, 12) if all(good[k])), None); say(f"RULE: the tested list takes over at {k} real drafts of the format" if k else "RULE: not by 12 drafts; the night's form stays until the format's average is older than that")
    open(os.path.join(N.HERE, "out", "look4.txt"), "w").write("\n".join(N.out_) + "\n")
