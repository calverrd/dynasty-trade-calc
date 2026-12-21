"""Follow-ups E and F (PLAN.md). usage: python3 lab_ef.py REPO FRAMES_DIR DL_DIR FPECR_GZ PLAYERS_CSV"""
import sys
PL = sys.argv.pop()
from lab import *  # noqa: F401,F403,E402
dp = pd.read_csv(f"{DL}/draft_picks.csv", low_memory=False); O = dp[dp.season.between(1999, 2010) & (dp.position == "WR")].rename(columns=dict(season="yr", pfr_player_name="name", gsis_id="gsis")).reset_index(drop=True)
print("\nold WR without a gsis id by round:", O[O.gsis.isna()].groupby("round").size().to_dict())
O["log_rank"] = np.log(O.groupby("yr").pick.rank(method="first") + 2); O["y"] = [y3(g, int(y), "WR")[0] for g, y in zip(O.gsis, O.yr)]; O["d3"] = (O.pick > 105).astype(float)
W = D["WR"]; W["d3"] = (W.pick > 105).astype(float)
print("== E. WR Day 3 flag"); r = {}
for n, c in (("rank", ["log_rank"]), ("rank + flag", ["log_rank", "d3"])): r[n] = fitp("WR", W, O, c)
dl = LL(O.y.values, r["rank + flag"]) - LL(O.y.values, r["rank"]); hi = boot(dl, O.yr.values, a=.05)
print(f"  1999-2010: n {len(O)} hits {int(O.y.sum())} | {LL(O.y.values, r['rank']).mean():.4f} -> {LL(O.y.values, r['rank + flag']).mean():.4f}, diff {dl.mean():+.4f} [one-sided 95% bounds {hi[0]:+.4f}, {hi[1]:+.4f}], better in {(pd.Series(dl).groupby(O.yr.values).sum() < 0).sum()} of 12")
for a, b, n in ((1, 32, "R1"), (33, 105, "R2-3"), (106, 300, "D3")):
    m = O.pick.between(a, b).values; print(f"    {n}: n {m.sum()} did {O.y[m].mean():.1%}; rank said {r['rank'][m].mean():.1%}, with flag {r['rank + flag'][m].mean():.1%}")
nE = loco("WR", W, COLS["WR"] + ["d3"]); d = LL(W.y.values, nE) - LL(W.y.values, base["WR"]); print(f"  2011-2023 held out (where the idea came from): {d.mean():+.4f}, better in {(pd.Series(d).groupby(W.yr.values).sum() < 0).sum()} of 13")

print("\n== F. odds shown before the draft (ESPN board, 2011-2021)")
B = E[E.yr.between(2011, 2021) & E.ovr_rk.notna()].copy(); B["yr"] = B.yr.astype(int); B["k"] = B.nm.map(norm) + "|" + B.yr.astype(str); B = B.sort_values("ovr_rk").drop_duplicates("k").reset_index(drop=True); B["prk"] = B.groupby(["yr", "pos"]).ovr_rk.rank(method="first")
A = pd.concat([D[p][["name", "yr", "pos", "pick", "gsis"]] for p in POS]); A["k"] = A.name.map(norm) + "|" + A.yr.astype(str); A = A.drop_duplicates("k").set_index("k")
P_ = pd.read_csv(PL, low_memory=False); nc = "display_name"; rc = "rookie_season"; P_["k"] = P_[nc].map(norm) + "|" + P_[rc].fillna(0).astype(int).astype(str); P_ = P_[P_.position.isin(["QB", "RB", "FB", "WR", "TE"])].drop_duplicates("k").set_index("k")
B["pick"] = B.k.map(A.pick); B["gsis"] = B.k.map(A.gsis).fillna(B.k.map(P_.gsis_id)); B["y"] = [y3(g, y, p)[0] for g, y, p in zip(B.gsis, B.yr, B.pos)]
allh = sum(int(D[p][D[p].yr <= 2021].y.sum()) for p in POS); print(f"  rows {len(B)}, drafted {B.pick.notna().mean():.0%}, hits {int(B.y.sum())} (undrafted hits {int(B[B.pick.isna()].y.sum())}: {', '.join(B[B.pick.isna() & (B.y == 1)].nm)}); drafted hits in these classes {allh}; ranks {B.ovr_rk.min():.0f}-{B.ovr_rk.max():.0f}, by class {B.groupby('yr').size().to_dict()}")
def said(tr_yrs_out, te):   # the page's rule: the pick curve, fed the board rank (WR: position rank)
    o = np.zeros(len(te))
    for p in POS:
        m = (te.pos == p).values; d = D[p][~D[p].yr.isin(tr_yrs_out)]; cc = "log_rank" if p == "WR" else "log_pick"; z = np.log(te.prk[m] + 2) if p == "WR" else np.log(np.minimum(te.ovr_rk[m].astype(float), 262))
        o[m] = LogisticRegression(C=1.).fit(d[[cc]].values, d.y.astype(int)).predict_proba(z.values[:, None])[:, 1]
    return o
B["q"] = 0.; B["q1"] = 0.; ab = []
for c in range(2011, 2022): B.loc[B.yr == c, "q"] = said([c], B[B.yr == c])
for c in range(2011, 2022):
    T = B[B.yr != c].copy(); T["q"] = 0.
    for j in T.yr.unique(): T.loc[T.yr == j, "q"] = said([c, j], T[T.yr == j])
    m = LogisticRegression(C=1e6).fit(lgt(T.q.values)[:, None], T.y.astype(int)); ab.append((m.coef_[0][0], m.intercept_[0])); B.loc[B.yr == c, "q1"] = m.predict_proba(lgt(B[B.yr == c].q.values)[:, None])[:, 1]
print("  F0 said / did:"); 
for a, b in ((0, .05), (.05, .1), (.1, .2), (.2, .4), (.4, .7), (.7, 1)): m = B.q.between(a, b, inclusive="left"); print(f"    {a:.0%}-{b:.0%}: n {m.sum()} said {B.q[m].mean():.0%} did {B.y[m].mean():.0%} | F1 says {B.q1[m].mean():.0%}") if m.any() else None
for p in POS: m = B.pos == p; print(f"    {p}: n {m.sum()} said {B.q[m].mean():.1%} did {B.y[m].mean():.1%}; AUC {auc(B.y[m].values, B.q[m].values):.3f}")
for a, b in ((1, 32), (33, 64), (65, 105), (106, 400)): m = B.ovr_rk.between(a, b); print(f"    board rank {a}-{b}: n {m.sum()} said {B.q[m].mean():.0%} did {B.y[m].mean():.0%}")
dl = LL(B.y.values, B.q1.values) - LL(B.y.values, B.q.values); lo, hi = boot(dl, B.yr.values, a=.05 / 6); print(f"  F1 slope {np.mean([x[0] for x in ab]):.2f}, shift {np.mean([x[1] for x in ab]):+.2f} | log loss {LL(B.y.values, B.q.values).mean():.4f} -> {LL(B.y.values, B.q1.values).mean():.4f}, diff {dl.mean():+.4f} [98.3% {lo:+.4f}, {hi:+.4f}], better in {(pd.Series(dl).groupby(B.yr.values).sum() < 0).sum()} of 11 | " + " ".join(f"{p} {dl[(B.pos == p).values].mean():+.4f}" for p in POS))
