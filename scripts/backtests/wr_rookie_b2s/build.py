"""WR rookie seasons, one row a rookie and one row a team game: what he did, and why he missed the games he missed.

    python3 build.py RAW_DIR [repo root]      # RAW_DIR caches the downloads; writes rookies.csv and weeks.csv here

Sources (GitHub releases, no key): nflverse draft_picks, schedules, stats_player_week, weekly_rosters (from 2002), injuries (from 2009), snap_counts (from 2013).
Drafted receivers, classes 1999-2026. Weeks 1-17 only, like B2S, so every rookie season has 16 team games.
Every team game falls in one of five boxes:
  P  he has a stat line (the site's rule for a game played)
  S  he had an offensive snap but no stat line (snap counts start in 2013)
  H  he wasn't available, and he didn't play: on a reserve list, suspended or exempt, or on that week's injury report (out, doubtful, questionable, or short of a full practice)
  B  he was available and didn't play: active or a healthy inactive, on a practice squad, or cut
  U  nobody can say: rosters start in 2002, and an inactive before 2009 has no injury report to read
The roster file changes in 2016. Before that its status column is the player's last status of the season, not that week's, so only its active / inactive code is read, and a
player's rows stop when he goes on injured reserve. So a missing row counts as H for a pick in rounds 1-3 (teams don't cut those as rookies: White 2015, Bryant 2010, Cooks 2014),
for anyone with a stat line in his last three team games, and for anyone already in H. Otherwise it counts as B.
Results: y1, y2, y3 = points a game in each season (PPR, 7+ games with a stat line, a shorter season = 0), b2s = the best two averaged (the site's B2S).
l2 and l3 = the same two later seasons by the live rookie model's rule (8+ games, every week).
A result is left blank until that season is over. The 2024 class's Years 2 and 3 are left blank on purpose: that class stays shut (JANUARY_PROCESS).
"""
import os, sys, urllib.request
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = sys.argv[1]; ROOT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REL = "https://github.com/nflverse/nflverse-data/releases/download"; FIRST, LAST, NOW = 1999, 2026, 2026; SHUT = 2024      # SHUT: the first class whose later seasons stay blank
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "RAM": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA", "GNB": "GB", "KAN": "KC", "NWE": "NE", "NOR": "NO", "SFO": "SF", "TAM": "TB"}      # the draft file spells some teams its own way
OFF = {"RES", "RSR", "RSN", "PUP", "NWT", "SUS", "EXE", "NFI"}      # reserve lists, not with team, suspended, exempt
STAT = ["targets", "receptions", "receiving_yards", "receiving_tds", "carries", "rushing_yards", "receiving_air_yards", "receiving_epa", "receiving_first_downs", "fantasy_points_ppr"]


def get(url, name):
    p = os.path.join(RAW, name)
    if not os.path.exists(p) or os.path.getsize(p) < 200: urllib.request.urlretrieve(url, p)
    return p


def main():
    dp = pd.read_csv(get(f"{REL}/draft_picks/draft_picks.csv", "draft_picks.csv"), low_memory=False); D = dp[(dp.position == "WR") & dp.season.between(FIRST, LAST)].copy()
    D["rank"] = D.groupby("season").pick.rank(method="first").astype(int); D["team"] = D.team.replace(TEAM); D = D.rename(columns={"season": "yr", "round": "rd", "pfr_player_name": "name", "gsis_id": "gsis"})[["name", "yr", "rd", "pick", "rank", "gsis", "team", "age"]]
    ids = set(D.gsis.dropna())
    W = pd.concat([pd.read_csv(get(f"{REL}/stats_player/stats_player_week_{y}.csv", f"nfl_week_{y}.csv"), usecols=["player_id", "season", "week", "season_type", "team"] + STAT, low_memory=False) for y in range(FIRST, NOW + 1)])
    W = W[(W.season_type == "REG") & W.player_id.isin(ids)].copy(); X = W.groupby(["player_id", "season"]).agg(g=("week", "count"), p=("fantasy_points_ppr", "sum")); live = {k: v.p / v.g if v.g >= 8 else 0.0 for k, v in X.iterrows()}      # the live rookie model's own season rule
    W = W[W.week <= 17].copy(); W["team"] = W.team.replace(TEAM); W[STAT] = W[STAT].fillna(0)
    g = pd.read_csv(get(f"{REL}/schedules/games.csv", "games.csv"), low_memory=False); g = g[(g.game_type == "REG") & (g.week <= 17) & g.home_score.notna() & (g.season >= FIRST)]
    T = pd.concat([g[["season", "week", c]].rename(columns={c: "team"}) for c in ("home_team", "away_team")]); T["team"] = T.team.replace(TEAM); T = {k: sorted(v.week) for k, v in T.groupby(["season", "team"])}
    pl = pd.read_csv(get(f"{REL}/players/players.csv", "players.csv"), low_memory=False)[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id")
    ros, inj, snp = {}, {}, {}
    for y in range(2002, NOW + 1):
        r = pd.read_csv(get(f"{REL}/weekly_rosters/roster_weekly_{y}.csv", f"roster_week_{y}.csv"), usecols=["team", "status", "gsis_id", "week", "game_type", "status_description_abbr"], low_memory=False); r = r[r.gsis_id.isin(ids) & (r.game_type == "REG")]
        r["o"] = r.status_description_abbr.map({"A01": 0, "I01": 1}).fillna(2) if y < 2016 else r.status.map({"ACT": 0, "INA": 1, "RES": 2, "PUP": 2}).fillna(3)      # a player moved mid-season is listed twice: his live row wins
        for x in r.sort_values("o", ascending=False).itertuples(): ros[(x.gsis_id, y, int(x.week))] = (TEAM.get(x.team, x.team), x.status, x.status_description_abbr)
    for y in range(2009, NOW + 1):
        r = pd.read_csv(get(f"{REL}/injuries/injuries_{y}.csv", f"injuries_{y}.csv"), usecols=["game_type", "week", "gsis_id", "report_status", "practice_status"], low_memory=False)
        for x in r[r.gsis_id.isin(ids) & (r.game_type == "REG")].itertuples(): inj[(x.gsis_id, y, int(x.week))] = x.report_status in ("Out", "Doubtful", "Questionable") or str(x.practice_status)[:3] in ("Did", "Lim")
    for y in range(2013, NOW + 1):
        r = pd.read_csv(get(f"{REL}/snap_counts/snap_counts_{y}.csv", f"snaps_{y}.csv"), usecols=["game_type", "week", "pfr_player_id", "offense_snaps", "offense_pct"], low_memory=False).merge(pl, left_on="pfr_player_id", right_on="pfr_id"); r = r[r.gsis_id.isin(ids) & (r.game_type == "REG")]
        for x in r.itertuples(): snp[(x.gsis_id, y, int(x.week))] = (x.offense_snaps, x.offense_pct)
    S = W.groupby(["player_id", "season"]).agg(g=("week", "count"), p=("fantasy_points_ppr", "sum")); ppg = {k: (int(v.g), v.p / v.g if v.g >= 7 else 0.0) for k, v in S.iterrows()}; by = {k: v.set_index("week") for k, v in W.groupby(["player_id", "season"])}
    done = NOW - 1; rows, weeks = [], []
    for r in D.itertuples():
        me = by.get((r.gsis, r.yr)); home = me.team.mode().iloc[0] if me is not None else r.team; box = []
        for w in range(1, 18):
            x = ros.get((r.gsis, r.yr, w)); tm = me.team[w] if me is not None and w in me.index else x[0] if x else home
            if w not in T.get((r.yr, tm), []): continue
            i = inj.get((r.gsis, r.yr, w), False); s = snp.get((r.gsis, r.yr, w), (0, 0.0)); st = [0.0] * len(STAT); st = [float(me.at[w, c]) for c in STAT] if me is not None and w in me.index else st
            if me is not None and w in me.index: b = "P"
            elif s[0] > 0: b = "S"
            elif not isinstance(r.gsis, str): b = "B"      # never on an NFL field
            elif r.yr < 2002: b = "U"
            elif x is None: b = "H" if r.rd <= 3 or "P" in [q[1] for q in box[-3:]] or box and box[-1][1] == "H" else "B"
            elif i or r.yr >= 2016 and x[1] in OFF: b = "H"
            else: b = "U" if r.yr < 2009 and x[2] == "I01" else "B"
            box.append((w, b, s[1], st)); weeks.append([r.yr, r.pick, len(box), w, b, round(s[1], 2)] + [round(v, 3) for v in st])
        n = {b: sum(q[1] == b for q in box) for b in "PSHBU"}; tot = np.sum([q[3] for q in box], 0) if box else np.zeros(len(STAT))
        y = [ppg.get((r.gsis, r.yr + j), (0, 0.0)) for j in range(3)]; ok = [r.yr <= done] + [r.yr + j <= done and r.yr < SHUT for j in (1, 2)]; b = sorted([v[1] for v in y], reverse=True)
        rows.append([r.name, r.yr, r.rd, r.pick, r.rank, r.gsis, r.age, len(box)] + [n[k] for k in "PSHBU"] + [round(v, 3) for v in tot] + [round(float(np.var([q[3][-1] for q in box if q[1] in "PSB"], ddof=1)), 2) if sum(q[1] in "PSB" for q in box) >= 4 else None] + [round(y[j][1], 4) if ok[j] else None for j in range(3)] + [y[j][0] if ok[j] else None for j in range(3)] + [round((b[0] + b[1]) / 2, 4) if all(ok) else None] + [round(live.get((r.gsis, r.yr + j), 0.0), 4) if ok[j] else None for j in (1, 2)])
    c = [s.replace("receiving_", "").replace("fantasy_points_ppr", "pts") for s in STAT]
    R = pd.DataFrame(rows, columns=["name", "yr", "rd", "pick", "rank", "gsis", "age", "tg", "gP", "gS", "gH", "gB", "gU"] + c + ["var", "y1", "y2", "y3", "g1", "g2", "g3", "b2s", "l2", "l3"]); R.to_csv(os.path.join(HERE, "rookies.csv"), index=False)
    pd.DataFrame(weeks, columns=["yr", "pick", "k", "week", "box", "snap"] + c).to_csv(os.path.join(HERE, "weeks.csv"), index=False)
    print(f"{len(R)} receivers, classes {FIRST}-{LAST}; {len(weeks)} team games; no NFL id: {int(R.gsis.isna().sum())}")
    # the results against the prospect lab's file, which was built apart from this one
    q = os.path.join(HERE, "..", "prospects_v3", "wr_inputs.csv")
    if os.path.exists(q): m = R.merge(pd.read_csv(q)[["yr", "pick", "best_two"]], on=["yr", "pick"]); m = m[m.b2s.notna() & m.best_two.notna()]; print(f"B2S against prospects_v3/wr_inputs.csv: {len(m)} rows, largest gap {(m.b2s - m.best_two).abs().max():.4f}")
    e = R[R.yr.between(2011, 2023)]; print("classes 2011-2023, share of rookie-year team games:", {k: round(e[f"g{k}"].sum() / e.tg.sum(), 3) for k in "PSHBU"}, "| team games a rookie:", e.tg.value_counts().to_dict())


if __name__ == "__main__": main()
