"""J72, step 0: real prices for the classes that had only a stand-in (2011-2018). Where men were TAKEN, no result of any class. -> orders.csv, out/prices.txt
  python prices.py RAW DRAFTS.json MFL_DIR
MFL_DIR: MyFantasyLeague's public averages, one request a season (R_YYYY.json: TYPE=adp&IS_KEEPER=R, rookie-only drafts; K_YYYY.json: IS_KEEPER=K, dynasty and keeper drafts; RS_ and KS_: the same with PERIOD=START, begun after the season's start). Outside the repo; only the class's order is kept here."""
import json, os, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "draft_night")]
import look2 as K2  # noqa: E402  (J71's readers, and through them J65's lab)
N, J = K2.N, K2.J; out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
TOP, PASSED = 36, 1.25                     # PASSED: a draft that never took him counts as 1.25 x its length, as on the board (N215)
REAL = [2013, 2014, 2015, 2016, 2017]      # 18 to 61 rookie-only drafts a class; 2011's and 2012's few are mostly full-roster drafts, 2018 has none
DYN = [2011, 2012, 2018]                   # these take the class's order in dynasty and keeper drafts (thousands a year)


def mfl(md, kind, ids, D, y):
    """the class's drafted men by MyFantasyLeague's average, drafts begun after the season's start taken out (their picks know Week 1), a draft that skipped a man counted as having passed him over -> place from 1"""
    def read(k):
        a = json.load(open(f"{md}/{k}_{y}.json")).get("adp", {}); p = a.get("player", []); return int(a.get("totalDrafts") or 0), {x["id"]: (float(x["averagePick"]), int(x["draftsSelectedIn"])) for x in (p if isinstance(p, list) else [p])}
    n0, A = read(kind); n1, B = read(kind + "S"); at = {(q, k): i for i, q, k in zip(D.index[D.yr == y], D.pos[D.yr == y], D.pick[D.yr == y])}; r = []
    for x, (a, c) in A.items():
        m = ids.get(x); a2, c2 = B.get(x, (0., 0)); c3 = c - c2
        if m and m[0] == y and (m[1], m[2]) in at and c3 > 0: r.append((at[(m[1], m[2])], (a * c - a2 * c2) / c3, c3))
    n = max(c for _, _, c in r); L = max(a for _, a, c in r if c >= .5 * n); s = pd.Series({i: (c / n) * a + (1 - c / n) * PASSED * L for i, a, c in r}); return s.rank(method="first").astype(int), n, n1


def main(raw, dj, md):
    L = J.Lab(raw, 2025); J.load_ids(L, raw); D = L.D; q = pd.read_csv(f"{raw}/db_playerids.csv", low_memory=False); q["position"] = q.position.replace({"FB": "RB"})
    ids = {str(m).split(".")[0].zfill(4): (int(y), p, int(o)) for m, y, p, o in zip(q.mfl_id, q.draft_year, q.position, q.draft_ovr) if m == m and y == y and o == o and p in J.POS}
    R = {y: mfl(md, "R", ids, D, y) for y in REAL}; K = {y: mfl(md, "K", ids, D, y) for y in sorted(REAL + DYN)}; say(f"{len(ids)} men with an id")
    say("Rookie-only drafts on MyFantasyLeague before the season: " + ", ".join(f"{y} {R[y][1]}" for y in REAL) + "; dynasty and keeper drafts: " + ", ".join(f"{y} {K[y][1]}" for y in K) + "; begun after its start and taken out: " + ", ".join(f"{y} {K[y][2]}" for y in K))
    stand = {f: L.orders(f) for f in ("sf", "1qb")}; miss = lambda a, b: float(np.mean([abs(a.get(i, len(a) + 1) - v) for i, v in b.items() if v <= TOP]))
    pl = lambda o: {i: s + 1 for s, i in enumerate(o)}; full = lambda y, s: [i for i, _ in sorted(s.items(), key=lambda t: t[1])] + [i for i in stand["1qb"][y] if i not in s]
    say("\nOne QB, places missed over the first 36 of the real rookie-only drafts"); G = []
    for y in REAL: a, b = miss(pl(stand["1qb"][y]), R[y][0]), miss(K[y][0], R[y][0]); G.append((a, b)); say(f"  {y}: the stand-in {a:.1f}, the class's order in dynasty and keeper drafts {b:.1f}")
    m = np.mean(G, axis=0); say(f"  average {m[0]:.2f}, {m[1]:.2f}: the dynasty order is closer in {sum(g[1] < g[0] for g in G)} of {len(G)}"); assert m[1] < m[0] and sum(g[1] < g[0] for g in G) >= 4
    one = {**{y: full(y, R[y][0]) for y in REAL}, **{y: full(y, K[y][0]) for y in DYN}}

    # superflex: the one-QB order turned into a superflex one, learned where both are real (Sleeper, 2021-2026)
    DR = json.load(open(dj))["drafts"]; S = {y: N.real(L, [d for d in DR if d["season"] == y and d["sf"] and N.usable(d)], y)[0] for y in N.CLS}; O1 = {y: N.real(L, [d for d in DR if d["season"] == y and not d["sf"] and N.usable(d, 200)], y)[0] for y in N.CLS}
    def XS(place, idx): f = D.loc[idx]; qb = (f.pos == "QB").values.astype(float); lk = np.log(f.pick.astype(float)); return np.column_stack([np.ones(len(f)), np.log([place[i] for i in idx]), qb, qb * lk, qb * np.log([place[i] for i in idx])])
    both = {y: [i for i in S[y] if i in O1[y]] for y in N.CLS}; o1 = {y: {i: v[0] for i, v in O1[y].items()} for y in N.CLS}
    fs = lambda ys: np.linalg.lstsq(np.vstack([XS(o1[y], both[y]) for y in ys]), np.concatenate([np.log([S[y][i][0] for i in both[y]]) for y in ys]), rcond=None)[0]
    def sf(place, idx, b): return [i for _, i in sorted(zip(XS(place, idx) @ b, idx))]
    say("\nSuperflex from the one-QB order, places missed over the first 36 of real superflex drafts, each class from a fit on the others"); G = []
    for y in N.CLS:
        g = dict(o1[y]); n = len(g); g.update({i: n + 1 + k for k, i in enumerate(i for i in D.index[D.yr == y] if i not in o1[y])}); r = {i: v[0] for i, v in S[y].items()}
        a, c = miss(pl(D[D.yr == y].assign(k=lambda d: d.pick - 18 * (d.pos == "RB")).sort_values(["k", "pick"]).index), r), miss(pl(sf(g, list(g), fs([z for z in N.CLS if z != y]))), r); G.append((a, c)); say(f"  {y}: the stand-in {a:.1f}, fitted {c:.1f}")
    m = np.mean(G, axis=0); say(f"  average {m[0]:.2f}, {m[1]:.2f}; fitted closer in {sum(g[1] < g[0] for g in G)} of {len(G)}"); assert m[1] < m[0] and sum(g[1] < g[0] for g in G) >= 5
    b2 = fs(N.CLS); two = {y: sf(pl(o), o, b2) for y, o in one.items()}

    r = [(f, y, s + 1, D.pos[i], int(D.pick[i])) for f, O in (("1qb", one), ("sf", two)) for y in sorted(O) for s, i in enumerate(O[y])]; pd.DataFrame(r, columns=["fmt", "yr", "place", "pos", "pick"]).to_csv(os.path.join(HERE, "orders.csv"), index=False)
    for y in sorted(one): say(f"\n{y}, one QB: " + ", ".join(D.name[i] for i in one[y][:14])); say(f"{y}, superflex: " + ", ".join(D.name[i] for i in two[y][:14]))
    say("\nHow far the old stand-in was from these orders over the first 36: " + ", ".join(f"{y} {miss(pl(stand['1qb'][y]), pl(one[y])):.1f}/{miss(pl(stand['sf'][y]), pl(two[y])):.1f}" for y in sorted(one)) + " (one QB / superflex)")
    for y in one: assert sorted(one[y]) == sorted(stand["1qb"][y]) == sorted(two[y]), y
    open(os.path.join(HERE, "out", "prices.txt"), "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
