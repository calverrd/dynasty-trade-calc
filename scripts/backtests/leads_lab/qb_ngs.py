#!/usr/bin/env python3
"""Leads lab (Dec 19, owner: "dig into each of the ones worth looking into"), lead 2: QB passing inputs from nflverse's
free Next Gen Stats file (time to throw, completion % over expected, aggressiveness, air yards differential), added to
the live weekly recipe for QBs only. One look, not a pass / fail lab: a lead is worth a filed plan only if it clears the
lab bar here (MAE range below 0 with Bonferroni k = 2, 4 of 5 seasons, rank not worse).
Run from a frame folder (build_proj.py's lab hook, train from 2013). NGS starts in 2016 (missing before, never 0).
usage: python3 qb_ngs.py PL_BASE NGS_CSV OUT_TXT
"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
PLB, NGS, OUT = sys.argv[1:4]
src = open(PLB).read().split("\nrun('base'); score('base')")[0]; NS = {"__name__": "pl_base"}; exec(compile(src, PLB, "exec"), NS)
D, F0, fit, SEASONS = NS["D"], list(NS["F"]), NS["fit"], NS["SEASONS"]
rng = np.random.default_rng(13); lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
M = ["avg_time_to_throw", "completion_percentage_above_expectation", "aggressiveness", "avg_air_yards_differential"]
n = pd.read_csv(NGS); n = n[n.season_type == "REG"]
wk = n[n.week > 0][["season", "week", "player_gsis_id"] + M].rename(columns={"player_gsis_id": "player_id"})
tot = n[n.week == 0][["season", "player_gsis_id"] + M].rename(columns={"player_gsis_id": "player_id"})
tot = tot.assign(season=tot.season + 1).rename(columns={c: "prev_" + c for c in M})   # last season's totals, for this season
D = D.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
D = D.merge(wk, on=["season", "week", "player_id"], how="left").merge(tot, on=["season", "player_id"], how="left")
g = D.groupby(["player_id", "season"], sort=False)
for c in M:
    sh = g[c].shift(1); D[c + "_std"] = sh.groupby([D.player_id, D.season]).transform(lambda x: x.expanding(min_periods=1).mean())
fg = (D.groupby(["player_id", "season"]).cumcount() == 0).values
assert D.loc[fg, M[0] + "_std"].isna().all(), "lookahead"
Q = D.position == "QB"
say(f"NGS coverage on QB rows by season (this season to date / last season): " + ", ".join(
    f"{s} {a:.0%}/{b:.0%}" for s, a, b in zip(*[D[Q].groupby("season")[c].apply(lambda x: x.notna().mean()).reindex(range(2014, 2027)).fillna(0).values if i else range(2014, 2027) for i, c in enumerate(["x", M[0] + "_std"])], D[Q].groupby("season")["prev_" + M[0]].apply(lambda x: x.notna().mean()).reindex(range(2014, 2027)).fillna(0).values)))
V = {"base": F0, "ngs_season": F0 + [c + "_std" for c in M], "ngs_season_prev": F0 + [c + "_std" for c in M] + ["prev_" + c for c in M]}
P = {}
for nm, fe in V.items():
    pred = pd.Series(np.nan, D.index)
    for S in SEASONS:
        tr = D[(D.season < S) & Q]; te = D[(D.season == S) & Q]
        a, b = fit(tr, te, fe); pred[te.index] = 0.5 * a + 0.5 * b
    P[nm] = pred.clip(lower=0)
T = D[D.season.isin(SEASONS) & Q]; y = T.ppr.values; w = (T.season * 100 + T.week).values
eb = np.abs(y - P["base"][T.index].values); K = len(V) - 1; al = 0.10 / K
def rk(p): return pd.DataFrame(dict(w=w, p=p, y=y)).groupby("w").apply(lambda g: g.p.rank().corr(g.y.rank())).mean()
say(f"\nQB, scored {SEASONS[0]}-{SEASONS[-1]} walk-forward, train from {int(D.season.min())}: {len(T)} QB-weeks; base MAE {eb.mean():.3f}, rank {rk(P['base'][T.index].values):.3f}")
for nm in list(V)[1:]:
    p = P[nm][T.index].values; d = np.abs(y - p) - eb
    W_ = pd.DataFrame(dict(w=w, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
    ix = rng.integers(0, len(s), (3000, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); lo, hi = np.percentile(bs, [50 * al, 100 - 50 * al])
    won = int((pd.Series(d).groupby(T.season.values).mean() < 0).sum()); r = rk(p) - rk(P["base"][T.index].values)
    say(f"  {nm:16} Δ{d.mean():+.4f} [{lo:+.4f},{hi:+.4f}] {won}/5 rank {r:+.4f} moved {int((np.abs(p - P['base'][T.index].values) > 0.1).sum())} -> "
        f"{'LEAD' if hi < 0 and won >= 4 and r >= 0 else 'no lead'}")
open(OUT, "w").write("\n".join(lines) + "\n")
