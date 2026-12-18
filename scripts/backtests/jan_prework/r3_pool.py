#!/usr/bin/env python3
"""R3 (NUMBERS N3; shadow): the weekly projection's player pool. build_proj.py projects a week for everyone who played
in the last 4 weeks (L198: s.week >= wk - 4) on a team that plays that week (plus last season's players in Weeks 1-2).
Who does that leave out, and what would a longer window cost? From nflverse weekly stats, regular season 2021-2025,
QB / RB / WR / TE, Weeks 3+ (Weeks 1-2 use last season's players too). Writes only OUT_FILE.
  missed   played this week with no game in the window before it (returning from injury or IR, a call-up)
  extra    in the window, team plays this week, but he didn't play (projected for nothing; a Sleeper status may still
           zero him on the page)
usage: python3 -I r3_pool.py RAW_DIR OUT_FILE
"""
import os, sys
import pandas as pd

RAW, OUT = sys.argv[1:3]; WINDOWS = [3, 4, 6, 8]; SEASONS = range(2021, 2026)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
S = pd.concat([pd.read_csv(os.path.join(RAW, f"stats_{y}.csv"), low_memory=False) for y in SEASONS])
S = S[(S.season_type == "REG") & S.position.isin(["QB", "RB", "WR", "TE"])]
S = S[["player_id", "season", "week", "position", "team" if "team" in S else "recent_team", "fantasy_points_ppr"]].rename(columns={"recent_team": "team", "fantasy_points_ppr": "ppr"})
G = pd.read_csv(os.path.join(RAW, "games.csv"), low_memory=False); G = G[(G.game_type == "REG") & G.season.isin(SEASONS)]
plays = set(zip(G.season, G.week, G.home_team)) | set(zip(G.season, G.week, G.away_team))
say(f"# R3: the 4-week player pool, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"rows: {len(S)} player-games 2021-2025 (nflverse weekly stats, regular season), Weeks 3+ scored")
games = {k: g.sort_values("week") for k, g in S.groupby(["player_id", "season"])}
say("\nwindow  missed games  missed with 10+ PPR  their PPR (per season)  extra projections (didn't play)  extra per week")
for W in WINDOWS:
    missed = missed10 = missed_pts = extra = 0; weeks = 0
    for (pid, y), g in games.items():
        wks = g.week.values; pts = dict(zip(g.week, g.ppr)); team = g.team.iloc[-1]
        for wk in range(3, int(G[G.season == y].week.max()) + 1):
            in_pool = any(wk - W <= w < wk for w in wks)
            played = wk in pts
            if played and not in_pool:
                missed += 1; missed10 += int(pts[wk] >= 10); missed_pts += pts[wk]
            if in_pool and not played and (y, wk, g[g.week < wk].team.iloc[-1] if (g.week < wk).any() else team) in plays:
                extra += 1
    nweeks = sum(int(G[G.season == y].week.max()) - 2 for y in SEASONS)
    say(f"{W:>4}    {missed:>12}  {missed10:>19}  {missed_pts / len(SEASONS):>22.0f}  {extra:>31}  {extra / nweeks:>14.1f}")
say("\nRead: a longer window catches players back from a short absence but projects more players who don't play. "
    "The page zeroes Out / IR / Doubtful players from Sleeper's statuses, so most extras never show as a number.")
open(OUT, "w").write("\n".join(lines) + "\n")
