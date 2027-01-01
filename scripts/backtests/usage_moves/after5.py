"""Counts made after the fourth set was scored, no pass or fail: how much of a riser's jump lasts, by why the teammate was missing. python3 -W ignore after5.py REPO FEATS RAW ROSTERS"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:5] + ["--dev"]; exec(compile(open(os.path.join(HERE, "lab5.py")).read().split('\nif MODE5 == "--dev":')[0], os.path.join(HERE, "lab5.py"), "exec"))
E = lists(D.pred, range(2016, 2026)); E = E[(E.sg == 1) & E.nx.notna()].copy(); big = 5; E["kind"] = np.where((E.m_long >= big) & (E.m_long >= E.m_short), "on reserve or gone", np.where(E.m_short >= big, "out, still active", "nobody with a role missing"))
print(f"list E's risers with later games, 2016-2025: {len(E)} (a missing teammate counts at {big}+ expected points a game)")
def row(g): return dict(n=len(g), players=g.id.nunique(), over=(g.nx > g.sx).mean(), kept=((g.nx - g.b_xfp).sum() / (g.n1_xfp - g.b_xfp).sum()), beyond=g.bx.mean(), pts=g.bp.mean())
for k, g in E.groupby("kind"):
    r = row(g); ids = g.id.unique(); by = {i: q for i, q in g.groupby("id")}; bs = [row(pd.concat([by[i] for i in rng.choice(ids, len(ids))]))["over"] for _ in range(1000)]; lo, hi = np.percentile(bs, [5, 95])
    print(f"  {k:28} {r['n']:4} ({r['players']} players): more work than his average {r['over']:.0%} (90% range {lo:.0%} to {hi:.0%}); {r['kept']:.0%} of the newest game's extra expected points still there; beyond his average {r['beyond']:+.2f} XFP, {r['pts']:+.2f} real")
for p in ("RB", "WR", "TE"): print(f"  {p}: " + "; ".join(f"{k} {(g.nx > g.sx).mean():.0%} of {len(g)}" for k, g in E[E.pos == p].groupby("kind")))
a, b = (E[E.kind == k] for k in ("on reserve or gone", "out, still active")); Z = pd.concat([a, b]); ids = Z.id.unique(); by = {i: q for i, q in Z.groupby("id")}; bs = []
for _ in range(1500): z = pd.concat([by[i] for i in rng.choice(ids, len(ids))]); u, v = row(z[z.kind == "on reserve or gone"]), row(z[z.kind == "out, still active"]); bs.append([u[c] - v[c] for c in ("over", "kept", "beyond")])
u, v = row(a), row(b); q = np.percentile(bs, [5, 95], axis=0); print("  reserve or gone less still active (90% ranges, players resampled): " + "; ".join(f"{n} {u[c] - v[c]:+.2f} [{q[0][i]:+.2f}, {q[1][i]:+.2f}]" for i, (c, n) in enumerate((("over", "share with more work"), ("kept", "share of the jump kept"), ("beyond", "XFP beyond his average")))))
