"""J70 sixth set (PLAN7.md, filed with this file). python3 -W ignore lab7.py REPO DP_GIT_CLONE [--dry]   (--dry shuffles every trade value change)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC2 = open(os.path.join(HERE, "lab2.py")).read(); CUT2 = "\ngain = lambda l, c, sg=None"; assert SRC2.count(CUT2) == 1
exec(compile(SRC2.split(CUT2)[0], os.path.join(HERE, "lab2.py"), "exec"))      # list E, exactly as scored
E = L["E"]; E = E[E.y >= 2021].copy(); gap = {}
for y in range(2021, LAST + 1):
    _, P = br.load_stats(ROOT, y)
    for t in E[E.y == y].itertuples():
        now = [r for r in P[t.id]["rows"] if t.W - 3 <= r["w"] <= t.W][-3:]; assert len(now) >= 2; assert abs(np.mean([float(r["xfp"] or 0) for r in now]) - t.n3_xfp) < 1e-9; gap[(t.y, t.W, t.id)] = np.mean([float(r["fp"] or 0) - float(r["xfp"] or 0) for r in now])
E["gap"] = [gap[(t.y, t.W, t.id)] for t in E.itertuples()]; E["there"] = E.gap >= 0
rng = np.random.default_rng(1229); print(f"{'DRY RUN, SHUFFLED VALUES' + chr(10) if DRY else ''}list E, 2021-2025, recap Weeks {min(WK)}-{max(WK)}; trade values over 6 weeks against similar players")
for sg, look, nm in ((1, 11, "risers"), (-1, 12, "fallers")):
    o, no_v, few = [], 0, 0
    for (y, W), g in E[E.sg == sg].groupby(["y", "W"]):
        a = snaps(y, W); on = {H.norm(q) for q in g.nm}
        if a is None: no_v += len(g); continue
        for t in g.itertuples():
            me = a[(a.key == H.norm(t.nm)) & (a.pos == t.pos)]
            if me.empty: no_v += 1; continue
            v0, ag = me.value_2qb0.iloc[0], me.age.iloc[0]; pe = a[(a.pos == t.pos) & ~a.key.isin(on) & a.value_2qb0.between(.75 * v0, 1.25 * v0) & ((a.age - ag).abs() <= 2)]
            if len(pe) < 3: few += 1; continue
            o.append(dict(y=y, id=t.id, there=t.there, ex=me.lr.iloc[0] - pe.lr.median(), v=v0))
    T = pd.DataFrame(o); T["b"] = T.ex > 0; A_, B_ = T[T.there], T[~T.there]; assert len(A_) >= 30 and len(B_) >= 30, "the split leaves too few on one side"
    d = A_.b.mean() - B_.b.mean(); ids = T.id.unique(); by = {i: g[["there", "b"]].values.astype(float) for i, g in T.groupby("id")}; bs = []
    for _ in range(10000):
        z = np.concatenate([by[i] for i in rng.choice(ids, len(ids))]); h = z[:, 0] == 1; bs.append(z[h, 1].mean() - z[~h, 1].mean())
    lo, hi = np.percentile(bs, [5 / 12, 100 - 5 / 12]); l9, h9 = np.percentile(bs, [5, 95]); per = [(g[g.there].b.mean() - g[~g.there].b.mean()) for _, g in T.groupby("y")]; ag = max(sum(p > 0 for p in per), sum(p < 0 for p in per)) if d else 0; ag = sum(np.sign(p) == np.sign(d) for p in per)
    print(f"Look {look}, {nm}: points there {A_.b.mean():.0%} of {len(A_)} ({A_.id.nunique()} players) beat similar players, points behind {B_.b.mean():.0%} of {len(B_)} ({B_.id.nunique()}); gap {100 * d:+.0f} points (k=12 range {100 * lo:+.0f} to {100 * hi:+.0f}; plain 90% {100 * l9:+.0f} to {100 * h9:+.0f}), "
          f"same way in {ag} of {len(per)} seasons: {'PASS' if lo > 0 or hi < 0 else 'a lean' if (l9 > 0 or h9 < 0) and ag >= 4 else 'fail'}")
    print(f"   median change against similar players: there {np.expm1(A_.ex.median()):+.1%}, behind {np.expm1(B_.ex.median()):+.1%}; left out: no value {no_v}, under 3 similar players {few}")
    for lab_, f in (("under 4,100 on KTC's scale", T.v < 1500), ("above", T.v >= 1500)): q = T[f]; print(f"   {lab_}: there {q[q.there].b.mean():.0%} of {q.there.sum()}, behind {q[~q.there].b.mean():.0%} of {(~q.there).sum()}")
