#!/usr/bin/env python3
"""B. Streamers reason "total" on unseen 2026: top 6 vs top 8 implied team total (PLAN.md in this folder; k = 1).
Ranking: ours alone (walk-forward, /tmp/jan/base.pkl), since Sleeper's 2026 weekly numbers aren't archived; the live
band on that ranking; QB / WR / TE listed (the reason's positions). Gain as r5_r7_r8.py: usable with minus without,
beyond a per-position logistic on the projection. Players who sat with no stat line aren't candidates here (no archive
row to add them), so usable rates run a little high; both thresholds see the same rows.
usage: python3 -I total_top6_2026.py BASE_PKL RAW_DIR OUT_FILE"""
import sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BASE, RAW, OUT = sys.argv[1:4]
Y, WK0, WK1, NB = 2026, 3, 14, 3000
BAND = {"QB": (13, 28), "RB": (25, 45), "WR": (30, 55), "TE": (10, 20)}; LINE = {"QB": 12, "RB": 24, "WR": 36, "TE": 12}
POS = ["QB", "WR", "TE"]
rng = np.random.default_rng(6)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
TK = lambda t: {"LAR": "LA"}.get(t, t)
B = pd.read_pickle(BASE); B = B[(B.season == Y) & B.week.between(WK0, WK1)].copy(); B["team"] = B.team.map(TK)
ST = pd.read_csv(f"{RAW}/stats_{Y}.csv", low_memory=False); ST = ST[(ST.season_type == "REG") & ST.position.isin(BAND)]
ST["fin"] = ST.groupby(["week", "position"]).fantasy_points_ppr.rank(ascending=False, method="first"); fin = ST.set_index(["week", "player_id"]).fin.to_dict()
INJ = pd.read_csv(f"{RAW}/inj_{Y}.csv", low_memory=False); INJ = INJ[INJ.game_type == "REG"]
rep = INJ.dropna(subset=["report_status"]).drop_duplicates(["week", "gsis_id"], keep="last").set_index(["week", "gsis_id"]).report_status.to_dict()
G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[(G.game_type == "REG") & (G.season == Y)]
imp = {}
for r in G.itertuples():
    if pd.notna(r.spread_line) and pd.notna(r.total_line):
        imp[(r.week, TK(r.home_team))] = (r.total_line + r.spread_line) / 2; imp[(r.week, TK(r.away_team))] = (r.total_line - r.spread_line) / 2
ir = pd.Series(imp).rename("imp").reset_index(); ir.columns = ["week", "team", "imp"]
ir["rk"] = ir.groupby("week").imp.rank(ascending=False, method="first"); irk = ir.set_index(["week", "team"]).rk.to_dict()
C = B[[rep.get((w, p), "") not in ("Out", "Doubtful") for w, p in zip(B.week, B.player_id)]].copy()
C["rk"] = C.groupby(["week", "position"]).proj.rank(ascending=False, method="first")
C = C[np.array([BAND[p][0] <= r <= BAND[p][1] for p, r in zip(C.position, C.rk)]) & C.position.isin(POS).values].copy()
C["usable"] = [fin.get((w, p), 99) <= LINE[pos] for w, p, pos in zip(C.week, C.player_id, C.position)]
C["irk"] = [irk.get((w, t), 99) for w, t in zip(C.week, C.team)]
C["exp"] = np.nan
for p in POS:
    m = LogisticRegression(C=1e6, max_iter=1000).fit(C.loc[C.position == p, ["proj"]], C.loc[C.position == p, "usable"])
    C.loc[C.position == p, "exp"] = m.predict_proba(C.loc[C.position == p, ["proj"]])[:, 1]
C["res"] = C.usable.astype(float) - C.exp
say("# B. Streamers 'total' reason on unseen 2026: top 6 vs top 8 (shadow; PLAN.md filed first; k = 1)")
say(f"window: {Y} Weeks {WK0}-{WK1}; listed QB / WR / TE on ours alone (live band): {len(C)} ({', '.join(f'{p} {int((C.position == p).sum())}' for p in POS)}); "
    f"usable {100 * C.usable.mean():.1f}%")
WKS = sorted(C.week.unique()); IX = rng.integers(0, len(WKS), (NB, len(WKS)))
def gain(t):
    tag = C.irk <= t
    a = C[tag].groupby("week").res.agg(["sum", "count"]).reindex(WKS).fillna(0); b = C[~tag].groupby("week").res.agg(["sum", "count"]).reindex(WKS).fillna(0)
    draws = a["sum"].values[IX].sum(1) / np.maximum(1, a["count"].values[IX].sum(1)) - b["sum"].values[IX].sum(1) / np.maximum(1, b["count"].values[IX].sum(1))
    return tag, C.res[tag].mean() - C.res[~tag].mean(), draws
t6, g6, d6 = gain(6); t8, g8, d8 = gain(8)
moved = int((t6 != t8).sum()); assert moved > 0
say(f"top 6: tagged {int(t6.sum())}, usable {100 * C.usable[t6].mean():.1f}%, gain {100 * g6:+.1f} [{100 * np.percentile(d6, 5):+.1f}, {100 * np.percentile(d6, 95):+.1f}]")
say(f"top 8 (live): tagged {int(t8.sum())}, usable {100 * C.usable[t8].mean():.1f}%, gain {100 * g8:+.1f} [{100 * np.percentile(d8, 5):+.1f}, {100 * np.percentile(d8, 95):+.1f}]")
dd = d6 - d8; lo, hi = np.percentile(dd, [5, 95])
say(f"top 6 minus top 8: {100 * (g6 - g8):+.1f} points of usable rate (90% range {100 * lo:+.1f} to {100 * hi:+.1f}); {moved} listed players tagged differently")
say(f"rule (PLAN): supports top 6 only if the range is above 0 -> {'supports top 6' if lo > 0 else 'top 8 stays'}")
say("\n## Where I'd look hardest for my own error")
say("- Ours alone, not the live blend; and no Sleeper-only 'sat' candidates, so this isn't the live list exactly.")
say("- 12 weeks of one season: a small sample; the range says how small.")
open(OUT, "w").write("\n".join(lines) + "\n")
