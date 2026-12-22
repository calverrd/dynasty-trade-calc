"""J24 Step 0 (espn_proj_lab/PLAN.md): does ESPN keep its pregame projection? python3 j24_step0.py PRE POST SLEEPER_SCHEDULE_JSON"""
import sys, json, pandas as pd, numpy as np
A, B = (pd.read_csv(f) for f in sys.argv[1:3]); S = pd.DataFrame(json.load(open(sys.argv[3]))); S = S[S.week == 15]
print("fetched", A.fetched.iloc[0], "->", B.fetched.iloc[0], "| Week 15 games by date and status now:", S.groupby(["date", "status"]).size().to_dict())
K = ["week", "espn_id"]; M = A.merge(B, on=K, how="outer", suffixes=("", "_b"), indicator=True); w = M[(M.week == 15)]
print("Week 15 rows: both", (w._merge == "both").sum(), "| only before", (w._merge == "left_only").sum(), "| only after", (w._merge == "right_only").sum())
w = w[w._merge == "both"].copy(); w["d"] = w.proj_b - w.proj; w["ad"] = w.d.abs()
def show(q, n):
    if not len(q): print(n, "none"); return
    e0, e1 = (q.actual_b - q.proj).abs(), (q.actual_b - q.proj_b).abs(); c = q[q.ad > .1]
    print(f"{n}: n={len(q)}; within 0.1: {(q.ad <= .1).mean():.1%}; changed {len(c)}, median |change| {c.ad.median():.2f}, to zero {(c.proj_b.abs() < .05).sum()}, from zero {(c.proj.abs() < .05).sum()}; MAE to actual {e0.mean():.3f} -> {e1.mean():.3f}"
          + (f"; changed rows moved toward the actual {(((c.actual_b - c.proj) * c.d) > 0).mean():.0%}, changed-row MAE {(c.actual_b - c.proj).abs().mean():.2f} -> {(c.actual_b - c.proj_b).abs().mean():.2f}" if len(c) else ""))
pl = w.actual.notna(); live = ~pl; proj = (w.proj > 0.05) | (w.proj_b > 0.05)
show(w[live], "FILED RULE, all players with games after the snapshot"); show(w[live & proj], "  of them projected above 0 before or after")
for p in ("QB", "RB", "WR", "TE", "K", "DST"): show(w[live & proj & (w.pos == p)], f"    {p}")
show(w[live & w.actual_b.notna() & (w.proj > .05) & (w.proj_b > .05)], "  projected both times and played"); show(w[pl], "Already played when the snapshot was taken")
for k in (13, 14): show((lambda q: q.assign(d=q.proj_b - q.proj, ad=(q.proj_b - q.proj).abs()))(M[(M.week == k) & (M._merge == "both")].copy()), f"Week {k} (finished before the snapshot)")
if "--rows" in sys.argv: print(w[live & (w.ad > .1)].sort_values("ad", ascending=False)[["name", "pos", "proj", "proj_b", "actual_b"]].round(2).to_string(index=False))
