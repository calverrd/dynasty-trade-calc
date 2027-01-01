"""J70, the "left early" mend (PLAN8.md, filed with this file). python3 -W ignore lab8.py REPO DP_GIT_CLONE [--dry]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, "lab2.py"); SRC2 = open(__file__).read(); CUT2 = "\nL = {k: [] for k in \"ACEF\"}"; assert SRC2.count(CUT2) == 1
exec(compile(SRC2.split(CUT2)[0], __file__, "exec"))
new, prev = {}, {}
for y in range(SCORE, LAST + 1):
    _, P = br.load_stats(ROOT, y)
    for t in D[(D.y == y) & D.low.astype(bool)].itertuples():
        g = [r for r in P[t.id]["rows"] if r["w"] <= t.W]; now = [r for r in g if t.W - 3 <= r["w"]][-3:]; lately = np.mean([r["snpp"] for r in now[:-1]]); new[t.Index] = lately >= 40 and now[-1]["snpp"] <= .5 * lately; prev[t.Index] = now[-2]["snpp"] <= .5 * t.e1_snap
D["low2"] = pd.Series(new).reindex(D.index).fillna(False).astype(bool); D["two"] = pd.Series(prev).reindex(D.index).fillna(False).astype(bool); assert not (D.low2 & ~D.low.astype(bool)).any()
L = {"E": [], "N": []}
for (y, W), g in D[D.y >= SCORE].groupby(["y", "W"]):
    for sg in (1, -1):
        L["E"].append(pick(g, sg, 15).assign(sg=sg)); L["N"].append(pick(g.assign(low=g.low2), sg, 15).assign(sg=sg))
L = {k: pd.concat(v) for k, v in L.items()}; gain = lambda l, c, sg=None: (l[c] * l.sg)[l.sg == sg if sg else slice(None)].groupby([l.y, l.W, l.sg]).mean().groupby(["y", "W"]).mean()
same = pd.Series(list(zip(L["N"].y, L["N"].W, L["N"].id))).isin(set(zip(L["E"].y, L["E"].W, L["E"].id))).mean(); assert same < 1, "the mend changes nothing"
per = (gain(L["N"], "bx") - gain(L["E"], "bx")).groupby(level="y").mean(); hit = lambda l: ((l.nx - l.sx) * l.sg > 0)[l.nx.notna() & (l.sg == -1)]
Z = D[(D.y >= SCORE) & D.floor & D.low.astype(bool) & (D.u1 <= -MOVE)]; out, stay = Z[~Z.low2], Z[Z.low2]; m = lambda f: f.missed.dropna().astype(float)
print(f"{'DRY RUN, SHUFFLED OUTCOMES' + chr(10) if DRY else ''}left early, {SCORE}-{LAST}: {len(Z)} by the old rule, {len(stay)} stay, {len(out)} let out ({out.two.mean():.0%} of them were under half in the game before too)")
print(f"missed his team's next game: let out {m(out).mean():.0%} of {len(m(out))}, stay {m(stay).mean():.0%} of {len(m(stay))}; expected points over the next 3 games against his average: let out {(out.nx - out.sx).mean():+.2f}, stay {(stay.nx - stay.sx).mean():+.2f}")
ok = m(out).mean() < m(stay).mean() and per.mean() >= -.02
print(f"Look 13: list gain {gain(L['E'], 'bx').mean():+.3f} -> {gain(L['N'], 'bx').mean():+.3f} ({per.mean():+.3f}, not lower in {(per >= 0).sum()} of {len(per)} seasons); fallers' side {gain(L['E'], 'bx', -1).mean():+.3f} -> {gain(L['N'], 'bx', -1).mean():+.3f}; right way {hit(L['E']).mean():.0%} -> {hit(L['N']).mean():.0%}; {same:.0%} same places: {'PASS' if ok else 'fail'}")
