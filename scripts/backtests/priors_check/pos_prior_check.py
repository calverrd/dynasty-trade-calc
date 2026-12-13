#!/usr/bin/env python3
"""Descriptive check of POS_PRIOR in scripts/proj/build_proj.py (Dec 12 2026). Not a test of a change: no pass rule,
nothing ships from it. It shows what the players who get the prior actually scored.

When it's used: a player with no regular-season games last season (rookies, players back from a lost year) has no
last-season PPG, so baseline_ppr pulls his season-to-date PPG toward POS_PRIOR instead (4 games of weight; in his
first game the baseline is POS_PRIOR itself). baseline_ppr is one of ~45 model inputs.

Population: nflverse weekly player stats, regular season, QB / RB / WR / TE, player-weeks that pass build_proj.py's
"played" rule (attempts + carries + targets > 0, or PPR points != 0). Statistic: mean fantasy_points_ppr per
player-week (full PPR, 4-point passing TDs, as build_proj.py's ppr target). "No last season" = no row in the previous
regular season's file, and games so far count every row, as build_proj.py builds prior_yr_ppr and games_played_std. Windows: 2020-2025 (build_proj.py's training seasons, FIRST_TRAIN = 2020) and 2000-2025
(every season the cached files support with a previous season; 1999 serves only as 2000's last season).
Usage: python3 -I pos_prior_check.py <dir with stats_1999.csv .. stats_2025.csv>
"""
import sys
import pandas as pd

RAW = sys.argv[1]
PRIOR = {"QB": 15.5, "RB": 8.5, "WR": 8.5, "TE": 6.5}   # build_proj.py as of patch 127
cols = ["player_id", "position", "season", "week", "season_type", "attempts", "carries", "targets", "fantasy_points_ppr"]
S = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", usecols=lambda c: c in cols, low_memory=False) for y in range(1999, 2026)],
              ignore_index=True)
S = S[(S.season_type == "REG") & S.position.isin(list(PRIOR))].copy()
for c in ["attempts", "carries", "targets", "fantasy_points_ppr"]:
    S[c] = pd.to_numeric(S[c], errors="coerce").fillna(0.0)
S["ppr"] = S.fantasy_points_ppr
# as build_proj.py: last season and games-so-far count every stats row; the "played" rule picks the rows scored
last = S.groupby(["player_id", "season"]).size().rename("pg").reset_index()
last["season"] += 1
S = S.merge(last, on=["player_id", "season"], how="left")
S = S.sort_values(["player_id", "season", "week"])
S["g"] = S.groupby(["player_id", "season"]).cumcount()   # games already in the file this season (0 = his first)
S = S[(S.attempts + S.carries + S.targets > 0) | (S.ppr != 0)]

for lo, hi in [(2020, 2025), (2000, 2025)]:
    D = S[(S.season >= lo) & (S.season <= hi)]
    print(f"\n{lo}-{hi}: {hi - lo + 1} seasons, {D.player_id.nunique():,} players, {len(D):,} player-weeks. Mean PPR per player-week.")
    print(f"{'pos':4} {'prior':>6} | {'all':>6} {'n':>7} | {'no last season':>14} {'n':>6} {'players':>7} | {'his 1st game':>12} {'n':>5} | {'share':>6}")
    for p in PRIOR:
        A = D[D.position == p]; N = A[A.pg.isna()]; F = N[N.g == 0]
        print(f"{p:4} {PRIOR[p]:6.1f} | {A.ppr.mean():6.2f} {len(A):7,} | {N.ppr.mean():14.2f} {len(N):6,} {N.player_id.nunique():7,} | "
              f"{F.ppr.mean():12.2f} {len(F):5,} | {len(N) / len(A):6.1%}")

D = S[(S.season >= 2020) & (S.season <= 2025) & (S.position == "QB")]
N = D[D.pg.isna()]
print("\nQBs 2020-2025, split at 20+ pass attempts that week (roughly: started):")
for lab, X in [("no last season", N), ("all", D)]:
    a, b = X[X.attempts >= 20], X[X.attempts < 20]
    print(f"  {lab:15} 20+ attempts {a.ppr.mean():5.2f} (n {len(a):,})   under 20 {b.ppr.mean():5.2f} (n {len(b):,})")
