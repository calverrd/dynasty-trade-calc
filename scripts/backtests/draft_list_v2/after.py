"""J72, step 4: the estimate and the drafts under way together (places only); today's old curve on real prices; the 2024 lists locked. PLAN.md, "Step 4".
  python after.py RAW DRAFTS.json FPECR.parquet      -> out/after.txt, locked_2024_v2.csv"""
import contextlib, hashlib, io, json, os, sys

import relist as Q
import numpy as np
import pandas as pd

N, J, K2, say = Q.N, Q.J, Q.K2, Q.say; HERE = Q.HERE; K_ = 1.08; UN = 1.25; DRAWS = 60


def mix(base, drafts, c, T=48):
    """placeAll's mix: base = {man: place}; drafts = the class's men in the order taken, cut after c picks"""
    took = {}
    for d in drafts:
        for s, i in enumerate(d[:c]): took.setdefault(i, []).append(np.log(s + 1))
    at = {}
    for i, mk in base.items():
        v = took.get(i, []); u = np.exp(np.mean(v)) if v else mk; out = [np.log(UN * min(c, len(d))) for d in drafts if i not in d[:c] and v and min(c, len(d)) > UN * u]; n = len(v) + len(out)
        w = n / (n + K_) if v else 0.; at[i] = np.exp(w * (sum(v) + sum(out)) / n + (1 - w) * np.log(mk)) if w else mk
    return {i: s + 1 for s, (i, _) in enumerate(sorted(at.items(), key=lambda t: t[1]))}


def step4(L, DR, est, stand):
    miss = lambda p, r: np.mean([abs(p.get(i, len(p) + 1) - v[0]) for i, v in r.items() if v[0] <= 36]); R = {}
    for y in N.CLS:
        pool = [q for q in DR if q["season"] == y and q["sf"] and N.usable(q, 3)]; early = [n for n, q in enumerate(pool) if q["day"] <= 1]; rng = np.random.default_rng(y)
        seq = {n: [i for i in (L.ids.get((y, p[1])) for p in sorted(pool[n]["picks"])) if i is not None] for n in early}
        for k in (1, 3, 6):
            for _ in range(DRAWS):
                pick = list(rng.choice(early, k, replace=False)); r, _n = N.real(L, [q for n, q in enumerate(pool) if n not in pick], y)
                for c in (6, 12, 24):
                    d = [seq[n] for n in pick]; R.setdefault((y, k, c), []).append((miss(est[y], r), miss(mix(est[y], d, c), r), miss(mix(stand[y], d, c), r)))
    say("\nStep 4. Places missed over the first 36, superflex, classes 2021-2026: the estimate alone / with the drafts under way / the stand-in with the drafts under way (the page now)")
    for k in (1, 3, 6):
        for c in (6, 12, 24):
            m = np.array([np.mean(R[(y, k, c)], axis=0) for y in N.CLS]); a = m.mean(0); say(f"  {k} draft{'s' * (k > 1)}, {c} picks in: {a[0]:.2f} / {a[1]:.2f} / {a[2]:.2f}; closer than the estimate in {(m[:, 1] < m[:, 0]).sum()} of 6, than the page now in {(m[:, 1] < m[:, 2]).sum()}")
            if (k, c) == (3, 12): ok = a[1] < a[0] and a[1] < a[2] and (m[:, 1] < m[:, 0]).sum() >= 4 and (m[:, 1] < m[:, 2]).sum() >= 4
    say(f"  RULE: the drafts under way go on top of the estimate: {'yes' if ok else 'no'}"); return ok


def oldcurve(L):
    say("\nToday's list with its live file's curve (learned on the stand-in) against the same formula relearned on real prices, on real prices, Years 1-3"); r = {}
    for k, (l, fmt, R) in J.LEAGUES.items():
        G = Q.League(L, k, L.P); y3 = L.worth(l, 3, Q.C13).values; O0 = {c: o for c, o in J.Lab.orders(L, fmt).items() if c <= 2023}
        for c in Q.C13:
            o = G.O[c]; e = G.ours((c,))[o]; pl = np.arange(1, len(o) + 1); m = Q.haul(l, R, -pl.astype(float), y3[o]); v = [J.value(b, pl, e) for b in (L.curve(G.y5, O0, c), G.curve((c,)))]; r[(k, c)] = (m, *[Q.haul(l, R, x, y3[o]) for x in v], sum(np.argsort(-v[0], kind="stable")[:36] != np.argsort(-v[1], kind="stable")[:36]))
    for kind, ls in J.PAIRS.items():
        g = [np.array([np.mean([100 * (r[(k, c)][j] - r[(k, c)][0]) / np.mean([r[(k, z)][0] for z in Q.C13]) for k in ls]) for c in Q.C13]) for j in (1, 2)]; say(f"  {kind}: old curve {g[0].mean():+.1f}% over the real price, ahead in {(g[0] > 0).sum()} of 13; relearned {g[1].mean():+.1f}%, ahead in {(g[1] > 0).sum()}; {np.mean([r[(k, c)][3] for k in ls for c in Q.C13]):.0f} of the first 36 places differ")


def lock(L):
    rows = []
    for k in J.LEAGUES:
        G = Q.League(L, k, L.P); o = G.O[2024]
        for f, w in (("today", .75),) + ((("half", .5),) if k in "CD" else ()): v = G.parts(2024, "now", w)[0][o]; rows += [(k, f, r + 1, G.ps[o[j]], int(G.pick[o[j]]), j + 1, round(float(v[j]), 3)) for r, j in enumerate(np.argsort(-v, kind="stable"))]
    p = os.path.join(HERE, "locked_2024_v2.csv"); pd.DataFrame(rows, columns=["league", "form", "rank", "pos", "pick", "market_place", "value"]).to_csv(p, index=False); say(f"\nThe class of 2024, locked (no result read): {len(rows)} rows, sha256 {hashlib.sha256(open(p, 'rb').read()).hexdigest()}")


def main(raw, dj, fp):
    assert mix({1: 1, 2: 2, 3: 3}, [], 6) == {1: 1, 2: 2, 3: 3} and mix({1: 1, 2: 2, 3: 3}, [[3, 1, 2]] * 5, 6)[3] == 1 and mix({i: i for i in range(1, 30)}, [list(range(2, 30))] * 3, 6)[20] == 20      # nobody drafted: as it was; five drafts agree: they win; not reached: he keeps his place
    say(Q.stamp(__file__)); L = J.Lab(raw, 2025); J.load_ids(L, raw); DR = json.load(open(dj))["drafts"]
    with contextlib.redirect_stdout(io.StringIO()): E = N.experts(L, fp, raw); R, FR, order, _ = N.part1(L, DR, E, "sf", 3, True); p, _, _ = K2.partA(R, FR, order, "sf")
    est = {y: {i: int(v) for i, v in order[y][p].items()} for y in N.CLS}; stand = {y: {i: int(v) for i, v in order[y]["P0"].items()} for y in N.CLS}
    step4(L, DR, est, stand); L.orders = lambda fmt: Q.orders(L, fmt); oldcurve(L); lock(L); open(os.path.join(HERE, "out", "after.txt"), "w").write("\n".join(Q.out_) + "\n")


if __name__ == "__main__": main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
