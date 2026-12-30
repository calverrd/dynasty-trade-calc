"""J72, after Fable's check (PLAN.md): the figures of points 1, 2 and 5, each made from the filed scripts with the one named change. Decides nothing.
  python after_check.py RAW DRAFTS.json FPECR.parquet      -> out/after_check.txt"""
import contextlib, io, json, os, re, sys, types

import relist as Q
import after as A
import numpy as np
HERE, N, J, K2, C13 = Q.HERE, Q.N, Q.J, Q.K2, Q.C13; out = []
def say(s): print(s, flush=True); out.append(s)


def night306(L, order, ord1, best):
    """relist.py's step 3 with the slide's spread at the page's 0.306 instead of the one that fits these classes' errors; also hands back its estimates"""
    src = open(os.path.join(HERE, "relist.py"), encoding="utf8").read(); a = 'sp = (E[(G.fmt, "sd")][c] ** 2 + (S_ * np.pi / 3 ** .5) ** 2) ** .5'; b = "    return use\n"; assert src.count(a) == 1 and src.count(b) == 1
    m = types.ModuleType("relist306"); m.__file__ = os.path.join(HERE, "relist.py"); exec(compile(src.replace(a, "sp = .306").replace(b, "    return use, E\n"), "relist306", "exec"), m.__dict__)
    slotP = Q.M.slot_odds(L)
    for k in J.LEAGUES: G = m.League(L, k, L.P); m._L[(k, 0)] = (G, L.worth(G.l, 3, C13).values, None)
    with contextlib.redirect_stdout(io.StringIO()): _, E = m.night(L, order, ord1, best)
    return m.out_, E


def main(raw, dj, fp):
    say(Q.stamp(__file__)); L = J.Lab(raw, 2025); J.load_ids(L, raw); DR = json.load(open(dj))["drafts"]
    with contextlib.redirect_stdout(io.StringIO()): X = N.experts(L, fp, raw); R, FR, order, _ = N.part1(L, DR, X, "sf", 3, True); R1, FR1, ord1, _ = N.part1(L, DR, X, "1qb", 200, False); p, _, _ = K2.partA(R, FR, order, "sf"); p1, _, _ = K2.partA(R1, FR1, ord1, "1qb")
    est = {y: {i: int(v) for i, v in order[y][p].items()} for y in N.CLS}; stand = {y: {i: int(v) for i, v in order[y]["P0"].items()} for y in N.CLS}
    # 5: a man counts once two of the drafts took him, as in rookie_adp.py (after.py: one)
    mix = A.mix
    def two(base, drafts, c, T=48):
        n = {}; [n.__setitem__(i, n.get(i, 0) + 1) for d in drafts for i in d[:c]]; return mix(base, [[i if n.get(i, 0) >= 2 else ("-", j, s) for s, i in enumerate(d[:c])] + d[c:] for j, d in enumerate(drafts)], c, T)
    A.mix = two; k0 = len(Q.out_)
    with contextlib.redirect_stdout(io.StringIO()): A.step4(L, DR, est, stand)
    A.mix = mix; say("\nPoint 5. Step 4 with the site's rule, a man counts once two drafts took him:"); [say(x) for x in Q.out_[k0:] if re.search(r"^  [36] drafts", x)]
    L.orders = lambda f: Q.orders(L, f); t, E = night306(L, order, ord1, {"sf": p, "1qb": p1})
    say("\nPoint 2. Step 3 with the slide's spread at the page's 0.306:"); [say(x) for x in t if re.search("over a seat|1/2|estimate alone", x)]
    say("\nPoint 1. The estimate's error over the first 36, ln(its place / the real one): its size, and how it goes with where our value puts him, ln(our place / the real one)")
    for fmt, k in (("sf", "A"), ("1qb", "C")):
        G = Q.League(L, k, L.P)
        for what, cs in (("2011-2020, no experts' file", range(2011, 2021)), ("2021-2023, the page's", range(2021, 2024))):
            e, v = [], []
            for c in cs: o = G.O[c]; at = {i: s + 1 for s, i in enumerate(E[(fmt, c)])}; w = G.ours((c,))[o]; r = np.empty(len(o)); r[np.argsort(-w, kind="stable")] = np.arange(1, len(o) + 1); s = np.arange(1, 37); e += list(np.log([at[i] for i in o[:36]] / s)); v += list(np.log(r[:36] / s))
            say(f"  {fmt}, {what}: {np.sqrt(np.mean(np.square(e))):.2f}, correlation {np.corrcoef(e, v)[0, 1]:+.2f}")
    open(os.path.join(HERE, "out", "after_check.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__": main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
