"""How much is a pass worth? The exam simulated from the locked odds alone. No result of any 2024-2026 player is read.

    python3 simulate_exam.py PROSPECTS_V3_DIR

Each draw: a truth (one model's odds, or the point halfway between the two on the log-odds scale), a swing shared by everyone in a class, then one random number per player that decides how far up the marks he gets.
Filed rule: lower error over all marks and all players, and lower in 2 of the 3 classes. Margin: how much lower it has to be so that a model that is no better passes 1 time in 10.
"""
import os, sys
import numpy as np, pandas as pd
D = sys.argv[1]; W, P = pd.read_csv(os.path.join(D, "frozen_2024_2026.csv")), pd.read_csv(os.path.join(D, "frozen_pos_2024_2026.csv")); W = W[W.label == "two"].rename(columns=lambda c: c.replace("v3_", "new_")).assign(pos="WR"); N = 40000; rng = np.random.default_rng(22)
lo = lambda p: np.log(p / (1 - p)); ex = lambda x: 1 / (1 + np.exp(-x)); clip = lambda p: np.clip(p, 1e-4, 1 - 1e-4)
def run(F, other, swing):
    M = [c[4:] for c in F if c.startswith("new_") and F[c].notna().all()]; a, b = (clip(F[[f"{n}_{m}" for m in M]].values) for n in ("new", other)); gain = (-np.log(a) + np.log(b), -np.log(1 - a) + np.log(1 - b)); cls = pd.factorize(F.yr)[0]; out = {}
    for name, T in (("neither", ex((lo(a) + lo(b)) / 2)), ("new", a), ("other", b)):
        d = np.zeros((N, 3))
        for i in range(0, N, 4000):
            z = rng.normal(0, swing, (4000, 3))[:, cls]; u = rng.random((4000, len(F))); q = ex(lo(T)[None] + z[:, :, None]); y = u[:, :, None] < q; e = np.where(y, gain[0][None], gain[1][None]).mean(2)
            for c in range(3): d[i:i + 4000, c] = e[:, cls == c].sum(1)
        out[name] = d
    n = np.array([(cls == c).sum() for c in range(3)]); f = lambda d, m=0: ((d.sum(1) / n.sum() < -m) & ((d < 0).sum(1) >= 2)); z = out["neither"]; grid = np.arange(0, .08, .0001); k = next(m for m in grid if f(z, m).mean() <= .10)
    x = out["new"].sum(1) / n.sum(); return f(z).mean(), f(out["other"]).mean(), f(out["new"]).mean(), k, f(out["new"], k).mean(), -x.mean(), x.std()
print("position, against          players  passes: neither better / other right / v3 right   margin (1 in 10)   v3 right, with the margin   v3's expected lead if right, and its noise")
for swing in (0.0, .3, .5):
    print(f"class swing {swing} on the log-odds scale")
    for pos, other in (("RB", "current"), ("RB", "January plan"), ("WR", "current"), ("TE", "current"), ("QB", "current")):
        F = (W if pos == "WR" else P[P.pos == pos]).reset_index(drop=True); r = run(F, other, swing); print(f"  {pos} {other:13s} {len(F):4d}      {100 * r[0]:3.0f}% / {100 * r[1]:3.0f}% / {100 * r[2]:3.0f}%      {r[3]:.4f}      {100 * r[4]:3.0f}%      {r[5]:.4f}  {r[6]:.4f}")
