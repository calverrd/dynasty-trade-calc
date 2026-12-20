"""Leads lab, lead 5: DynastyProcess values (expert-consensus based) against KTC and FantasyCalc, all put on KTC's scale
by rank. Rerun of an earlier comparison script on the Dec 18-19 files. usage: python3 -I dp_compare.py FOLDER
"""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr
import sys; R = sys.argv[1]   # folder with ktc.json, data/fc/, dp_now.csv (DynastyProcess values-players.csv) and ids.csv (db_playerids)
dp = pd.read_csv(f"{R}/dp_now.csv", dtype={"fp_id": str})
ids = pd.read_csv(f"{R}/ids.csv", dtype=str, usecols=["fantasypros_id", "sleeper_id"]).dropna().drop_duplicates("fantasypros_id")
dp = dp.merge(ids, left_on="fp_id", right_on="fantasypros_id", how="left")
k = json.load(open(f"{R}/ktc.json"))["players"]
K = pd.DataFrame([{"sleeper_id": str(p.get("sleeperId")), "name": p["playerName"], "pos": p["position"], "age": p.get("age"),
                   "k_sf": p["superflexValues"]["value"], "k_1q": p["oneQBValues"]["value"]} for p in k if p.get("sleeperId")])
def fc(fn, col):
    f = json.load(open(f"{R}/data/fc/{fn}")); d = pd.DataFrame(f["players"], columns=f["fields"])
    return d[["sleeperId", "val"]].rename(columns={"sleeperId": "sleeper_id", "val": col}).astype({"sleeper_id": str})
F = fc("fc-sf-ppr1-none.json", "f_sf").merge(fc("fc-1qb-ppr1-none.json", "f_1q"), on="sleeper_id", how="outer")
M = K.merge(F, on="sleeper_id", how="inner").merge(dp[["sleeper_id", "value_1qb", "value_2qb", "ecr_2qb", "ecr_1qb"]], on="sleeper_id", how="inner")
print("matched in all three:", len(M), "| KTC", len(K), "FC", len(F), "DP", len(dp), "DP with sleeper id", dp.sleeper_id.notna().sum())
def onto(src, ref):   # put a source on KTC's scale by rank (quantile map), so curves don't matter
    r = src.rank(ascending=False, method="first").astype(int) - 1
    return np.sort(ref.values)[::-1][r.values]
for fmt, kc, fcc, dc in (("Superflex", "k_sf", "f_sf", "value_2qb"), ("1QB", "k_1q", "f_1q", "value_1qb")):
    D = M.dropna(subset=[kc, fcc, dc]).copy()
    D = D[(D[kc] >= 1500) | (D[fcc] >= 1500)].copy()   # players that matter in trades
    D["F"] = onto(D[fcc], D[kc]); D["P"] = onto(D[dc], D[kc]); D["K"] = D[kc].astype(float)
    lk = np.log(D.K); lf = np.log(D.F); lp = np.log(D.P)
    print(f"\n== {fmt}: {len(D)} players worth 1,500+ on KTC or FC (all put on KTC's scale by rank)")
    print(f"  rank agreement (Spearman): KTC-FC {spearmanr(D.K, D.F)[0]:.3f}  KTC-DP {spearmanr(D.K, D.P)[0]:.3f}  FC-DP {spearmanr(D.F, D.P)[0]:.3f}")
    print(f"  typical gap (median |log ratio|): KTC-FC {np.median(abs(lk-lf)):.1%}  KTC-DP {np.median(abs(lk-lp)):.1%}  FC-DP {np.median(abs(lf-lp)):.1%}")
    mid = (lk + lf) / 2; lo, hi = np.minimum(lk, lf), np.maximum(lk, lf)
    inside = ((lp >= lo) & (lp <= hi)).mean(); farther = (abs(lp - mid) > abs(lk - mid)).mean()
    print(f"  DP between KTC and FC: {inside:.0%} of players; DP farther from the KTC/FC middle than KTC and FC are from each other: {farther:.0%}")
    # how much would a 3-way blend move a player vs the current 50/50 blend
    b2 = (lk + lf) / 2; b3 = (lk + lf + lp) / 3; mv = np.exp(b3 - b2) - 1
    print(f"  three-way blend vs today's 50/50: median move {np.median(abs(mv)):.1%}, 90th pct {np.percentile(abs(mv),90):.1%}, moves 10%+: {(abs(mv)>=0.10).sum()}")
    D["mv"] = mv; D["dp_vs_mid"] = np.exp(lp - mid) - 1
    for lab, s in (("DP much higher than KTC+FC", D.sort_values("dp_vs_mid", ascending=False).head(10)), ("DP much lower than KTC+FC", D.sort_values("dp_vs_mid").head(10))):
        print("  " + lab + ": " + "; ".join(f"{r['name']} {r['pos']} {r['age']:.0f} ({r.dp_vs_mid:+.0%})" for _, r in s.iterrows()))
    # by group: where does DP lean
    D["grp"] = np.select([D.pos.eq("QB"), D.pos.eq("TE"), (D.pos.eq("RB")) & (D.age >= 26), (D.pos.eq("WR")) & (D.age >= 28), D.age <= 23.5], ["QB", "TE", "RB 26+", "WR 28+", "age 23.5 or under"], "other")
    print("  DP vs the KTC/FC middle, median by group: " + "; ".join(f"{g} {np.median(x.dp_vs_mid):+.0%} (n {len(x)})" for g, x in D.groupby("grp")))
