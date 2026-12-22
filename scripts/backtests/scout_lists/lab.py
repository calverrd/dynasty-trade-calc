"""Scout's fill-in order (F1) and the Rebuild list's age penalty (A1). Rules: PLAN.md. python3 -W ignore lab.py REPO DP_GIT_CLONE [--dry]"""
import datetime as dt, json, os, re, sys
import numpy as np, pandas as pd
ROOT, DP = sys.argv[1:3]; DRY = "--dry" in sys.argv; rng = np.random.default_rng(1223); K = 2
sys.path[:0] = [os.path.join(ROOT, "scripts/report"), os.path.join(ROOT, "scripts/backtests/scout_trade_values")]
import build_report as br, t4_helpers as H
H.DP = DP; DEEP = {"QB": 53, "RB": 92, "WR": 118, "TE": 50}; mean = lambda v: float(np.mean(v)) if len(v) else np.nan
def verdict(name, new, old, by, unit):
    d = pd.DataFrame({"d": (new - old).values, "y": [i[0] for i in new.index]}); d["c"] = [f"{i[0]}-{i[1]}" if by == "week" else i[0] for i in new.index]; cl = d.groupby("c").d.mean(); bs = [cl.iloc[rng.integers(0, len(cl), len(cl))].mean() for _ in range(10000)]
    lo, hi = np.percentile(bs, [5 / K, 100 - 5 / K]); per = d.groupby("y").d.mean(); up = int((per > 0).sum()); ok = lo > 0 and up >= .75 * len(per)
    print(f"{name}: {old.mean():.2f} -> {new.mean():.2f} {unit} ({d.d.mean():+.2f}, k={K} range {lo:+.2f} to {hi:+.2f}, {len(cl)} {'weeks' if by == 'week' else 'seasons'} resampled), better in {up} of {len(per)} seasons ({per.index.min()}-{per.index.max()}): {'PASS' if ok else 'fail'}")
if DRY: print("DRY RUN, SHUFFLED OUTCOMES")

print("## F1. This week's fill-ins: last-4 usage against the projection"); rows = []
for y in range(2022, 2026):
    pr = pd.read_csv(f"{ROOT}/data/archive/sleeper-proj-{y}.csv.gz", dtype={"sleeper_id": str}); proj = {(r.sleeper_id, int(r.week)): r.pts_ppr for r in pr.itertuples() if r.pts_ppr > 0}
    d, P = br.load_stats(ROOT, y)
    for p in P.values():
        if p["pos"] not in DEEP or not p["sl"]: continue
        for W in range(4, 18):
            past = [r for r in p["rows"] if r["w"] < W]; L = [r for r in past if r["w"] >= W - 4]; q = proj.get((str(p["sl"]), W))
            if len(past) == 0: continue
            now = [r["fp"] for r in p["rows"] if r["w"] == W]
            rows.append(dict(y=y, W=W, pos=p["pos"], id=p["sl"], tot=sum(r["fp"] for r in past), use=mean([r["wopr"] if p["pos"] in ("WR", "TE") else r["xfp"] for r in L]) if len(L) >= 2 else np.nan, proj=q, out=now[0] if now else 0.0))
F = pd.DataFrame(rows); F["rk"] = F.groupby(["y", "W", "pos"]).tot.rank(ascending=False, method="first"); F = F[np.array([a > DEEP[b] for a, b in zip(F.rk, F.pos)]) & F.use.notna() & F.proj.notna()]
if DRY: F["out"] = F.groupby("y").out.transform(lambda v: v.sample(frac=1, random_state=1).values)
F = F.groupby(["y", "W", "pos"]).filter(lambda g: len(g) >= 6); t3 = lambda c: F.sort_values(c, ascending=False).groupby(["y", "W", "pos"]).head(3).groupby(["y", "W", "pos"]).out.mean()
a, b = t3("proj").sort_index(), t3("use").sort_index(); verdict("F1 points of the 3 listed", a, b, "week", "PPR points"); print(f"    {len(F)} player-weeks, {F.id.nunique()} players; by position " + "; ".join(f"{p} {b.xs(p, level='pos').mean():.2f} -> {a.xs(p, level='pos').mean():.2f} ({len(a.xs(p, level='pos'))} weeks)" for p in DEEP if p in a.index.get_level_values("pos")))
print(f"    everyone in the pool: {F.out.mean():.2f}; the two lists share {np.mean([len(set(g.nlargest(3, 'proj').id) & set(g.nlargest(3, 'use').id)) / 3 for _, g in F.groupby(['y', 'W', 'pos'])]):.0%} of names")

print("\n## A1. The Rebuild list with and without the x0.4 for age"); src = open(f"{ROOT}/index.html").read()
i = src.index("function age2y"); blk = src[src.rindex("AGE_2Y = {", 0, i):i]; T = {p: [float(v) for v in re.search(p + r": \[([^\]]+)\]", blk)[1].split(",")] for p in DEEP}; OLD = {k: int(v) for k, v in re.findall(r"(\w+): (\d+)", re.search(r"TAKE_OLD_AGE = \{([^}]+)\}", src)[1])}
assert OLD == {"RB": 26, "WR": 28, "TE": 29, "QB": 31} and all(len(v) == 15 for v in T.values()), (OLD, T)
def age2y(p, a):   # index.html age2y()
    x = max(0, min(14, a - 21.5)); j = min(13, int(x)); return (T[p][j] + (T[p][j + 1] - T[p][j]) * (x - j)) * (.85 ** (a - 35) if a > 35 else 1)
def snap(d):
    import subprocess, io
    sha = subprocess.run(["git", "-C", DP, "rev-list", "-n", "1", f"--before={d.isoformat()} 23:59", "HEAD", "--", H.DP_FILE], capture_output=True, text=True).stdout.strip(); q = pd.read_csv(io.StringIO(subprocess.run(["git", "-C", DP, "show", f"{sha}:{H.DP_FILE}"], capture_output=True, text=True).stdout))
    q = q[q.pos.isin(DEEP)].copy(); q["key"] = q.player.map(H.norm); return q.sort_values("value_2qb", ascending=False).drop_duplicates(["key", "pos"])
ktc = sorted([(p.get("superflexValues") or {}).get("value") or 0 for p in json.load(open(f"{ROOT}/ktc.json"))["players"] if p.get("position") in DEEP], reverse=True)
new, old, info = {}, {}, []
for y in range(2020, 2025):
    for m in (10, 11, 12):
        s0, s1 = snap(dt.date(y, m, 7)), snap(dt.date(y + 2, m, 7)); s1 = s1.assign(k1=[ktc[min(j, len(ktc) - 1)] if v > 0 else 0 for j, v in enumerate(s1.value_2qb)])
        s0["prk"] = s0.groupby("pos").value_2qb.rank(ascending=False, method="first"); g = s0[np.array([a > DEEP[b] for a, b in zip(s0.prk, s0.pos)]) & (s0.value_2qb > 0) & s0.age.notna()].merge(s1[["key", "pos", "k1"]], on=["key", "pos"], how="left").fillna({"k1": 0})
        if DRY: g["k1"] = g.k1.sample(frac=1, random_state=y + m).values
        g["b"] = [v * age2y(p, a) for v, p, a in zip(g.value_2qb, g.pos, g.age)]; g["old"] = [a >= OLD[p] for p, a in zip(g.pos, g.age)]; g["a"] = g.b * np.where(g.old, .4, 1)
        new[(y, m)], old[(y, m)] = g.nlargest(10, "b").k1.mean(), g.nlargest(10, "a").k1.mean(); info.append((len(g), g.nlargest(10, "b").old.mean(), g.nlargest(10, "a").old.mean()))
verdict("A1 value two years later, top 10", pd.Series(new), pd.Series(old), "y", "on KTC's scale"); z = np.array(info); print(f"    {int(z[:, 0].mean())} players a snapshot; past-age players in the top 10: {z[:, 2].mean():.0%} with the x0.4, {z[:, 1].mean():.0%} without")
