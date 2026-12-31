"""J70 second set (PLAN2.md, filed with this file): the usage forecast with two guards. python3 -W ignore lab2.py REPO DP_GIT_CLONE [--dry]"""
import os
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab.py")).read(); CUT = '\nL = {k: [] for k in "ABCD"}'; assert SRC.count(CUT) == 1
exec(compile(SRC.split(CUT)[0], "lab.py", "exec"))   # rows, the walk-forward line and the forecast, exactly as scored in the first set
VS = SRC[SRC.index("SN = {}"):SRC.index('print("(e) trade values')]; exec(compile(VS, "lab.py:values", "exec"))
MOVE = 8   # NUMBERS N36's cut, on the usage-only score
def pick(g, sg, n, limited=True):
    f = g[g.floor & ((g.u3 * sg >= MOVE) | (g.u1 * sg >= MOVE)) & (g.pred * sg > 0)]
    if sg < 0 and limited: f = f[~f.low.astype(bool)]
    return f.assign(k=lambda t: t.pred * sg).nlargest(n, "k")
L = {k: [] for k in "ACEF"}
for (y, W), g in D[D.y >= SCORE].groupby(["y", "W"]):
    for sg in (1, -1):
        a = g[g.floorA & (g.d * sg >= 8)].assign(k=lambda t: t.d * sg).nlargest(15, "k"); f = g[g.floor]; c = f[(f.u3 * sg > 0) | (f.u1 * sg > 0)].assign(k=lambda t: t.pred * sg).nlargest(len(a), "k")
        for q, l in (("A", a), ("C", c), ("E", pick(g, sg, len(a))), ("F", pick(g, sg, len(a), False))): L[q].append(l.assign(sg=sg, same=l.id.isin(a.id), inC=l.id.isin(c.id)))
L = {c: pd.concat(v) for c, v in L.items()}
gain = lambda l, c, sg=None: (l[c] * l.sg)[l.sg == sg if sg else slice(None)].groupby([l.y, l.W, l.sg]).mean().groupby(["y", "W"]).mean()
print(f"{'DRY RUN, SHUFFLED OUTCOMES' + chr(10) if DRY else ''}lists scored {SCORE}-{LAST}, {len(L['A'].groupby(['y', 'W']))} list-weeks; places A {len(L['A'])}, E {len(L['E'])} ({len(L['E']) / len(L['A']):.0%})")
for c, nm in (("A", "shipped"), ("C", "forecast, no guards (first set)"), ("E", "forecast with both guards"), ("F", "report: E without the limited rule")):
    l = L[c]; hit = ((l.nx - l.sx) * l.sg > 0)[l.nx.notna()]
    print(f"\n{c}. {nm}: expected points {gain(l, 'bx').mean():+.2f} (risers {gain(l, 'bx', 1).mean():+.2f}, fallers {gain(l, 'bx', -1).mean():+.2f}); real points {gain(l, 'bp').mean():+.2f}; right way {hit[l.sg == 1].mean():.0%} risers, {hit[l.sg == -1].mean():.0%} fallers; "
          f"on A {l.same.mean():.0%}, on C {l.inC.mean():.0%}; positions " + ", ".join(f"{p} {(l.pos == p).mean():.0%}" for p in ("RB", "WR", "TE")))
    if c == "A": continue
    per = (gain(l, "bx") - gain(L["A"], "bx")).groupby(level="y").mean(); pp = (gain(l, "bp") - gain(L["A"], "bp")).mean(); bs = per.values[rng.integers(0, len(per), (10000, len(per)))].mean(1); lo, hi = np.percentile(bs, [5 / 4, 100 - 5 / 4]); up = int((per > 0).sum())
    ok = lo > 0 and up >= .75 * len(per) and pp >= 0 and len(l) >= .8 * len(L["A"])
    print(f"   against A: {per.mean():+.3f} (k=4 range {lo:+.3f} to {hi:+.3f}), better in {up} of {len(per)} seasons; real points {pp:+.3f}" + (f": {'PASS' if ok else 'fail'}" if c == "E" else ""))
    print("   by position: " + "; ".join(f"{p} {(l.bx * l.sg)[l.pos == p].mean():+.2f} (A {(L['A'].bx * L['A'].sg)[L['A'].pos == p].mean():+.2f})" for p in ("RB", "WR", "TE")))
assert 0 < (~L["E"].inC).mean() and len(L["F"][L["F"].sg == -1].merge(L["E"][L["E"].sg == -1], on=["y", "W", "id"])) < (L["F"].sg == -1).sum(), "a guard changes nothing"
z = D[(D.y >= SCORE) & D.floor & D.low.astype(bool) & (D.u1 <= -MOVE)]; print(f"\nlimited fallers left off (a week's worth {len(z) / 80:.1f}): {z.missed.dropna().astype(float).mean():.0%} missed the team's next game; expected points over the next 3 games {(z.nx - z.sx).mean():+.2f} against their own average ({z.nx.notna().sum()} with 2+ games)")
print("trade values, 2020-2025, risers who beat similar players over 6 weeks:")
for c in "ACE":
    ex, v = [], []
    for (y, W), g in L[c][(L[c].sg == 1) & (L[c].y >= 2020)].groupby(["y", "W"]):
        a = snaps(y, W); on = {H.norm(q) for q in g.nm}
        if a is None: continue
        for t in g.itertuples():
            me = a[(a.key == H.norm(t.nm)) & (a.pos == t.pos)]
            if me.empty: continue
            v0, ag = me.value_2qb0.iloc[0], me.age.iloc[0]; pe = a[(a.pos == t.pos) & ~a.key.isin(on) & a.value_2qb0.between(.75 * v0, 1.25 * v0) & ((a.age - ag).abs() <= 2)]
            if len(pe) >= 3: ex.append(me.lr.iloc[0] - pe.lr.median()); v.append(v0)
    ex, v = np.array(ex), np.array(v); print(f"  {c}: {(ex > 0).mean():.0%} of {len(ex)}" + (f"; under 4,100 on KTC's scale {(ex[v < 1500] > 0).mean():.0%} of {(v < 1500).sum()}, above {(ex[v >= 1500] > 0).mean():.0%} of {(v >= 1500).sum()}" if len(ex) else ""))
