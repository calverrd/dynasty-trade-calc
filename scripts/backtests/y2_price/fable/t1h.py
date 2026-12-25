"""Receivers: sensitivity to one class, and the walk-forward fit with plain inputs. Classes 2011-2023 only."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from scipy.stats import spearmanr
d = pd.read_pickle(sys.argv[1]); d2 = pd.read_pickle(sys.argv[2]); assert d.yr.max() <= 2023 and (d.name.values == d2.name.values).all()
for c in ("tgt_g", "g"): d[c] = d2[c].values
C = sorted(d.yr.unique()); z, e, yr, gap = d.z.values, d.e.values, d.yr.values, d.gapm.values; dear = d.value_feb.values >= 1000; wr = (d.pos == "WR").values; y = np.log((z + 50) / (e + 50)); pc = lambda v: 100 * (np.exp(v) - 1)
def slope(g, mask): idx = np.flatnonzero(mask); return np.linalg.lstsq(np.column_stack([g[idx] / 10] + [(yr[idx] == c) * 1.0 for c in np.unique(yr[idx])]), y[idx], rcond=None)[0][0]
m = dear & wr; print(f"dear receivers, per 10 points of our gap: all six classes {pc(slope(gap, m)):+.0f}% (n={m.sum()}); " + "; ".join(f"without {c} {pc(slope(gap, m & (yr != c))):+.0f}% (n={(m & (yr != c)).sum()})" for c in C))
print("   same for the walk-forward fit of the live inputs: " + f"all {pc(slope(d.g_live_walk.values, m)):+.0f}%; " + "; ".join(f"without {c} {pc(slope(d.g_live_walk.values, m & (yr != c))):+.0f}%" for c in C))
for nm_, g in (("ours", gap), ("live inputs, walk-forward", d.g_live_walk.values), ("NFL pick for the prior, walk-forward", d.g_pick_walk.values)):
    a, b = m & (g >= 10), m & (g <= -10); print(f"   {nm_}: dear receivers flagged MORE {a.sum()} ({100*(z[a].sum()/e[a].sum()-1):+.0f}%), LESS {b.sum()} ({100*(z[b].sum()/e[b].sum()-1):+.0f}%); same flag as ours: {int((a & (gap>=10)).sum())} MORE, {int((b & (gap<=-10)).sum())} LESS; all receivers: MORE {int((wr & (g>=10)).sum())}, LESS {int((wr & (g<=-10)).sum())}")
print("   flagged receivers under 1,000 by ours:", ", ".join(f"{r.name_} {r.yr} {r.gapm:+.0f} ({r.value_feb:.0f} to {r.z:.0f})" for r in d[wr & ~dear & (np.abs(gap) >= 10)].rename(columns=dict(name="name_")).itertuples()))
# plainest walk-forward receiver model: NFL pick and targets per team game only
H = pd.read_csv(_P.BT + "/rookies_v2/wr_odds.csv"); H = H[(H.games >= 2) & (H.yr <= 2023)].reset_index(drop=True); H["hit"] = (((H.y2 + H.y3) / 2) >= 14 - 1e-9) * 1
dp = pd.read_csv(_P.RAW + "/draft_picks.csv", low_memory=False); dp = dp[dp.season.between(2011, 2023) & (dp.position == "WR")][["season", "pick", "gsis_id"]]
W = pd.concat([pd.read_csv(_P.RAW + f"/stats_player_week_{s}.csv", usecols=["player_id", "season", "season_type", "targets"], low_memory=False) for s in range(2011, 2024)]); W = W[W.season_type == "REG"].merge(dp, left_on=["player_id", "season"], right_on=["gsis_id", "season"]); H = H.merge(W.groupby(["season", "pick"]).targets.sum().rename("tgt").reset_index().rename(columns=dict(season="yr")), on=["yr", "pick"], how="left").fillna(dict(tgt=0)); H["tpt"] = H.tgt / np.where(H.yr >= 2021, 17, 16)
f = lambda g: np.column_stack([np.log(g.pick) - 4, g.tpt / 4]); out = {}
for c in C: trn, te = H.yr <= c - 2, H.yr == c; p = LogisticRegression(C=1, max_iter=5000).fit(f(H[trn]), H.hit[trn]).predict_proba(f(H[te]))[:, 1]; out.update({(c, k): v for k, v in zip(H.pick[te], p)})
g2 = np.array([100 * (out.get((a, b), np.nan) - p) if w_ else 0.0 for a, b, p, w_ in zip(d.yr, d.pick, d.price, wr)]); rng = np.random.default_rng(4); bs = []
for _ in range(2000): pk = rng.choice(C, 6); idx = np.concatenate([np.flatnonzero(m & (yr == c)) for c in pk]); yy = np.concatenate([np.full((m & (yr == c)).sum(), j) for j, c in enumerate(pk)]); bs.append(np.linalg.lstsq(np.column_stack([g2[idx] / 10] + [(yy == j) * 1.0 for j in range(6)]), y[idx], rcond=None)[0][0])
a, b = m & (g2 >= 10), m & (g2 <= -10); print(f"plainest walk-forward receiver odds (NFL pick and targets per team game, fit on finished classes only): per 10 points {pc(slope(g2, m)):+.0f}% [{pc(np.percentile(bs, 5)):+.0f}, {pc(np.percentile(bs, 95)):+.0f}]; correlation with our gap {np.corrcoef(g2[m], gap[m])[0,1]:.2f}; dear receivers MORE {a.sum()} ({100*(z[a].sum()/e[a].sum()-1):+.0f}%), LESS {b.sum()} ({100*(z[b].sum()/e[b].sum()-1):+.0f}%); rank correlation by class {[round(spearmanr(g2[m & (yr == c)], y[m & (yr == c)])[0], 2) for c in C]}")
