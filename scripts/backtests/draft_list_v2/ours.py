"""J72, step 5: our model alone. PLAN.md, "Step 5".   python ours.py RAW DRAFTS.json FPECR.parquet   -> out/ours.txt"""
import contextlib, io, json, os, sys
from multiprocessing import get_context

import relist as Q
import numpy as np
N, J, K2, M, say, C13 = Q.N, Q.J, Q.K2, Q.M, Q.say, Q.C13; _G = {}


def haul(l, R, V, y, ahead, mu=None, rounds=None, n=400):
    P = min(len(V), 95); mu = np.log(np.arange(1, len(V) + 1) + Q.A_) if mu is None else mu; return Q._c.haul(P, l["teams"], rounds or R, n, Q.D_(Q.A_), Q.D_(Q.S_), ahead, Q.CAND, Q.arr(mu, P), Q.arr(V, P), Q.arr(y, P))


def job(a):
    k, c = a; G, S, y3, est, kind = _G[k]; l, R, o = G.l, G.R, G.O[c]; y = y3[o]; pl = np.arange(1., len(o) + 1); e, s, b = G.ours((c,))[o], S.ours((c,))[o], G.curve((c,)); at = {i: n + 1 for n, i in enumerate(est[c])}; ep = np.array([at[i] for i in o], float); mu = np.log(ep + Q.A_); h = np.sqrt(J.F(b, pl) * e); he = np.sqrt(J.F(b, ep) * e)
    spv = _G["sd"][(k, c)]; night = M.haul(l, R, np.log(ep), e, y, b, .5, int(kind == "oneqb"), spv, 400)
    return k, c, dict(market=haul(l, R, -pl, y, 0), today=haul(l, R, J.value(b, pl, e), y, 0), O=haul(l, R, e, y, 0), OA=haul(l, R, e, y, 1), HA=haul(l, R, h, y, 1), slot=haul(l, R, s, y, 0), night=night, OAn=haul(l, R, e, y, 1, mu), HAn=haul(l, R, he, y, 1, mu),
                      m1=haul(l, R, -pl, y, 0, rounds=1), O1=haul(l, R, e, y, 0, rounds=1), t1=haul(l, R, J.value(b, pl, e), y, 0, rounds=1)), int((np.argsort(-e, kind="stable")[:36] != np.argsort(-J.value(b, pl, e), kind="stable")[:36]).sum())


def main(raw, dj, fp):
    say(Q.stamp(__file__)); L = J.Lab(raw, 2025); J.load_ids(L, raw); DR = json.load(open(dj))["drafts"]
    with contextlib.redirect_stdout(io.StringIO()):
        E = N.experts(L, fp, raw); R, FR, order, _ = N.part1(L, DR, E, "sf", 3, True); R1, FR1, ord1, _ = N.part1(L, DR, E, "1qb", 200, False); p, _, _ = K2.partA(R, FR, order, "sf"); p1, _, _ = K2.partA(R1, FR1, ord1, "1qb")
    L.orders = lambda f: Q.orders(L, f); P0, P1 = L.P, M.slot_odds(L); D = L.D; X = lambda i: np.column_stack([np.ones(len(i)), np.log(D.pick[i].astype(float)), *[(D.pos[i] == q) * 1. for q in ("QB", "RB", "TE")], (D.pos[i] == "QB") * np.log(D.pick[i].astype(float))]); EST = {}
    for fmt, o4, key in (("sf", order, p), ("1qb", ord1, p1)):      # step 3's estimate, as there
        O = L.orders(fmt); EST[fmt] = {}
        for c in C13:
            if c >= 2021: EST[fmt][c] = list(o4[c][key].sort_values().index); continue
            z = [y for y in C13 if y != c]; b = np.linalg.lstsq(np.vstack([X(O[y][:60]) for y in z]), np.concatenate([np.log(np.arange(1, len(O[y][:60]) + 1)) for y in z]), rcond=None)[0]; EST[fmt][c] = [i for _, i in sorted(zip(X(O[c]) @ b, O[c]))]
    _G["sd"] = {}
    for k, (l, fmt, _r) in J.LEAGUES.items():
        G, S = Q.League(L, k, P0), Q.League(L, k, P1); _G[k] = (G, S, L.worth(l, 3, C13).values, EST[fmt], next(q for q, v in J.PAIRS.items() if k in v)); er = {c: [np.log((EST[fmt][c].index(i) + 1) / (s + 1)) for s, i in enumerate(G.O[c][:36])] for c in C13}
        for c in C13: _G["sd"][(k, c)] = float((np.mean(np.concatenate([er[y] for y in C13 if y != c]) ** 2) + (Q.S_ * np.pi / 3 ** .5) ** 2) ** .5)
    with get_context("fork").Pool(4) as pool: got = pool.map(job, [(k, c) for k in J.LEAGUES for c in C13], chunksize=1)
    H = {(k, c): h for k, c, h, _ in got}; assert sum(m for *_, m in got) > 0; B = {k: np.mean([H[(k, c)]["market"] for c in C13]) for k in J.LEAGUES}; B1 = {k: np.mean([H[(k, c)]["m1"] for c in C13]) for k in J.LEAGUES}; use = {}
    for kind, ls in J.PAIRS.items():
        g = lambda f, base="market", Z=B: np.array([np.mean([100 * (H[(k, c)][f] - H[(k, c)][base]) / Z[k] for k in ls]) for c in C13]); t = lambda v: f"{v.mean():+.1f}% [{Q.boot(v, 5):+.1f}, {Q.boot(v, 95):+.1f}], ahead in {(v > 0).sum()} of 13, 2021-23 {v[-3:].mean():+.1f}"
        say(f"\n{kind}, % over drafting by the real price, classes 2011-2023, Years 1-3"); [say(f"  {n:44s} {t(g(f))}") for n, f in (("today's list (3/4 price)", "today"), ("O, our model alone", "O"), ("OA, our model alone, waiting when he'll last", "OA"), ("HA, half and half, waiting", "HA"), ("O with the NFL pick in place of our odds", "slot"), ("the evening's list on the estimate", "night"), ("OA on the estimate", "OAn"), ("HA on the estimate", "HAn"))]
        say("  O by class: " + " ".join(f"{str(c)[2:]}:{x:+.0f}" for c, x in zip(C13, g("O")))); a, b1 = g("O1", "m1", B1), g("t1", "m1", B1); say(f"  Round 1 alone: O {a.mean():+.1f}% over the price, ahead in {(a > 0).sum()}; today's list {b1.mean():+.1f}%, ahead in {(b1 > 0).sum()}")
        for name, base, fs in (("today's list", "today", ("O", "OA", "HA")), ("the evening's list", "night", ("O", "OAn", "HAn"))):
            for f in fs: d = g(f, base); lo = Q.boot(d, 5 / 3); ok = d.mean() > 0 and (d > 0).sum() >= 9 and lo > 0 and d[-3:].mean() >= 0; use.setdefault((kind, base), []).extend([f] if ok else []); say(f"    {f} over {name}: {d.mean():+.1f}, low end {lo:+.1f}, ahead in {(d > 0).sum()}, 2021-23 {d[-3:].mean():+.1f}; {'PASSES' if ok else 'ahead, not proven' if d.mean() > 0 and (d > 0).sum() >= 8 else 'fails'}")
        say(f"  RULE, {kind}: " + "; ".join(f"against {n}: {', '.join(use[(kind, b)]) or 'nothing passes'}" for n, b in (("today's list", "today"), ("the evening's list", "night"))))
    say("\nReal drafts of 2021-2023, our seat straight down our model alone, against the managers' own picks, Years 1-3")
    for kind, k, sf in (("superflex", "A", True), ("one QB", "C", False)):
        G, _s, y3, _e, _k = _G[k]
        for n, a, z in (("begun within 3 days", -.5, 3), ("5 to 21 days after", 5, 21)):
            T = {c: [] for c in (2021, 2022, 2023)}
            for q in DR:
                c = q["season"]
                if c not in T or bool(q["sf"]) != sf or not N.usable(q, 200) or not a <= q["day"] <= z: continue
                got = {m[0]: L.ids.get((c, m[1])) for m in q["picks"]}; got = {m: i for m, i in got.items() if i is not None}
                if len(got) < 12 or len(got) < .75 * len(q["picks"]): continue
                o = np.array(G.O[c]); lst = list(o[np.argsort(-G.ours((c,))[o], kind="stable")]); t = q["teams"]; x = 0.
                for seat in range(t):
                    gone = set()
                    for m in range(1, max(got) + 1):
                        r = got.get(m)
                        if r is None: continue
                        if (m - 1) % t == seat: u = next(i for i in lst if i not in gone); gone.add(u); x += y3[u]
                        else: gone.add(r if r not in gone else next(i for i in o if i not in gone))
                T[c].append((x / t, sum(y3[i] for i in got.values()) / t))
            v = {c: 100 * (np.mean([a for a, _ in w]) / np.mean([b for _, b in w]) - 1) for c, w in T.items() if w}; say(f"  {kind}, {n} ({sum(map(len, T.values()))} drafts): {np.mean(list(v.values())):+.1f}% ({'/'.join(f'{x:+.0f}' for x in v.values())})")
    open(os.path.join(Q.HERE, "out", "ours.txt"), "w").write("\n".join(Q.out_) + "\n")


if __name__ == "__main__": main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
