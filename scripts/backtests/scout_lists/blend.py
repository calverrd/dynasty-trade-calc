"""F1 again with the page's real blend (PLAN.md, follow-up). python3 -W ignore blend.py REPO OURS_PKL [--dry]"""
import sys, os
import numpy as np, pandas as pd
ROOT, OURS = sys.argv[1:3]; DRY = "--dry" in sys.argv; rng = np.random.default_rng(1224); sys.path.insert(0, os.path.join(ROOT, "scripts/report")); import build_report as br
DEEP, A = {"QB": 53, "RB": 92, "WR": 118, "TE": 50}, {"QB": 30, "RB": 60, "WR": 72, "TE": 24}; W0 = {"QB": .6, "RB": .25, "WR": .3, "TE": .45}   # index.html PROJ_BLEND
O = pd.read_pickle(OURS); ours = {(a, int(s), int(w)): p for a, s, w, p in zip(O.player_id, O.season, O.week, O.proj)}; rows = []; mean = lambda v: float(np.mean(v))
for y in range(2022, 2026):
    pr = pd.read_csv(f"{ROOT}/data/archive/sleeper-proj-{y}.csv.gz", dtype={"sleeper_id": str}); sl = {(r.sleeper_id, int(r.week)): r.pts_ppr for r in pr.itertuples() if r.pts_ppr > 0}
    for pid, p in br.load_stats(ROOT, y)[1].items():
        if p["pos"] not in DEEP or not p["sl"]: continue
        for W in range(4, 18):
            past = [r for r in p["rows"] if r["w"] < W]; L = [r for r in past if r["w"] >= W - 4]; s, o = sl.get((str(p["sl"]), W)), ours.get((pid, y, W))
            if past: now = [r["fp"] for r in p["rows"] if r["w"] == W]; rows.append(dict(y=y, W=W, pos=p["pos"], id=pid, tot=sum(r["fp"] for r in past), use=mean([r["wopr"] if p["pos"] in ("WR", "TE") else r["xfp"] for r in L]) if len(L) >= 2 else np.nan, sl=s, ours=o, out=now[0] if now else 0.0))
F = pd.DataFrame(rows); F["rk"] = F.groupby(["y", "W", "pos"]).tot.rank(ascending=False, method="first"); F["blend"] = F.sl + F.pos.map(W0) * (F.ours - F.sl)
if DRY: F["out"] = F.groupby("y").out.transform(lambda v: v.sample(frac=1, random_state=1).values); print("DRY RUN, SHUFFLED OUTCOMES")
def show(lab, G, new, old):
    t = lambda c: G.sort_values(c, ascending=False).groupby(["y", "W", "pos"]).head(3).groupby(["y", "W", "pos"]).out.mean(); a, b = t(new), t(old); d = (a - b); w = d.groupby(level=["y", "W"]).mean(); bs = [w.iloc[rng.integers(0, len(w), len(w))].mean() for _ in range(10000)]; lo, hi = np.percentile(bs, [5, 95]); per = d.groupby(level="y").mean()
    print(f"  {lab}: {b.mean():.2f} -> {a.mean():.2f} ({d.mean():+.2f}, 90% {lo:+.2f} to {hi:+.2f}), better in {(per > 0).sum()} of {len(per)} seasons | " + "; ".join(f"{p} {b.xs(p, level='pos').mean():.2f} -> {a.xs(p, level='pos').mean():.2f}" for p in DEEP if p in a.index.get_level_values("pos"))); return lo > 0 and (per > 0).sum() >= 3
for nm, N in (("deep pool (the owner's leagues)", DEEP), ("pool A (shallower leagues)", A)):
    g = F[np.array([a > N[b] for a, b in zip(F.rk, F.pos)]) & F.use.notna() & F.sl.notna()]; have = g.blend.notna().mean(); G = g[g.blend.notna()].groupby(["y", "W", "pos"]).filter(lambda q: len(q) >= 6)
    print(f"\n## {nm}: {len(G)} player-weeks, {G.id.nunique()} players, 2022-2025 Weeks 4-17; ours on file for {have:.0%} of rows"); ok = show("blend against last-4 usage", G, "blend", "use"); show("blend against Sleeper alone", G, "blend", "sl")
    print(f"  runs high (+) or low (-): ours {(G.ours - G.out).mean():+.2f}, Sleeper {(G.sl - G.out).mean():+.2f}, blend {(G.blend - G.out).mean():+.2f}; on the blend's top 3 {(lambda q: (q.blend - q.out).mean())(G.sort_values('blend', ascending=False).groupby(['y', 'W', 'pos']).head(3)):+.2f}")
    if N is DEEP: print(f"  F1 {'HOLDS' if ok else 'DOES NOT HOLD'} on the real blend")
