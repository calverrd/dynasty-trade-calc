"""Rookie seasons at every position: one row a rookie and one row a team game. What he did, and why he missed the games he missed.

    python3 build.py RAW_DIR      # RAW_DIR caches the downloads; writes <pos>_rookies.csv and <pos>_weeks.csv here

The receiver lab's builder (../wr_rookie_b2s/build.py, filed Dec 22 2026) with a position switch; its receiver rows come out the same. Sources, the five boxes (P S H B U) and the roster rules are described there.
  Points a game: PPR; TE 1.5 a catch; QB 6-point passing touchdowns.
  y1, y2, y3 (the site's season rule for the hit):  WR, RB, TE 7+ games in weeks 1-17, best two of three averaged;  QB 8+ games in any week, best one of three. A shorter season = 0.
  l1, l2, l3 (the live rookie page's season rule):  8+ games in any week.
  best_any, best_yr, seasons, hits (career so far):  8+ game seasons through the last finished one: his best, the year of it, how many he has, and how many reached the mark (WR, RB 14; TE 12; QB 20).
  A game (y1 to hits), for WR, RB and TE: a snap, a target, a carry or a pass (the owner, Dec 21 2026; before 2013, any stat line). Until the rebuild of January 2027 any stat line counted and a game on the field without one didn't.
  Fullbacks are left out (the owner, Dec 11 2026; mended.py).
  A QB's game counts as played when he threw a pass or ran (the live rookie page's rule).
Later seasons stay blank from the class of SHUT on: it is shut until its own one-time tests are done. The dates are scripts/predraft/seasons.py's.
"""
import os, sys, urllib.request
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "predraft")); import mended
from seasons import DONE, NOW, SHUT      # the season under way, the last finished one, the first class whose later seasons stay blank

HERE = os.path.dirname(os.path.abspath(__file__)); REL = "https://github.com/nflverse/nflverse-data/releases/download"; FIRST, LAST = 1999, NOW
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "RAM": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA", "GNB": "GB", "KAN": "KC", "NWE": "NE", "NOR": "NO", "SFO": "SF", "TAM": "TB"}      # the draft file spells some teams its own way
OFF = {"RES", "RSR", "RSN", "PUP", "NWT", "SUS", "EXE", "NFI"}; STAT = ["targets", "receptions", "receiving_yards", "receiving_tds", "carries", "attempts", "pts"]


def get(raw, url, name):
    p = os.path.join(raw, name)
    if not os.path.exists(p) or os.path.getsize(p) < 200: urllib.request.urlretrieve(url, p)
    return p


def main():
    raw = sys.argv[1]; G = lambda u, n, **k: pd.read_csv(get(raw, f"{REL}/{u}", n), low_memory=False, **k); D = G("draft_picks/draft_picks.csv", "draft_picks.csv"); D = D[D.position.isin(["WR", "RB", "TE", "QB"]) & D.season.between(FIRST, LAST)].copy()
    D["rank"] = D.groupby(["position", "season"]).pick.rank(method="first").astype(int); D["team"] = D.team.replace(TEAM); D = D.rename(columns={"season": "yr", "round": "rd", "pfr_player_name": "name", "gsis_id": "gsis", "position": "pos"})[["pos", "name", "yr", "rd", "pick", "rank", "gsis", "team"]]; D = D[[k not in mended.FULLBACKS for k in zip(D.name, D.yr)]]; ids = set(D.gsis.dropna()); pos_of = dict(zip(D.gsis, D.pos))
    c = ["player_id", "season", "week", "season_type", "team", "targets", "receptions", "receiving_yards", "receiving_tds", "carries", "attempts", "passing_tds", "fantasy_points_ppr"]; W = pd.concat([G(f"stats_player/stats_player_week_{y}.csv", f"nfl_week_{y}.csv", usecols=c) for y in range(FIRST, NOW + 1)])
    W = W[(W.season_type == "REG") & W.player_id.isin(ids)].copy(); W["team"] = W.team.replace(TEAM); W[c[5:]] = W[c[5:]].fillna(0); W["pos"] = W.player_id.map(pos_of); W["pts"] = W.fantasy_points_ppr + np.where(W.pos == "TE", .5 * W.receptions, np.where(W.pos == "QB", 2 * W.passing_tds, 0.0))
    # a season's games: for WR, RB and TE a week with a snap, a target, a carry or a pass (mended.games; the owner, Dec 21); for a QB any stat line, as before
    S = pd.concat([G(f"snap_counts/snap_counts_{y}.csv", f"snaps_{y}.csv", usecols=["season", "week", "game_type", "pfr_player_id", "offense_snaps"]) for y in range(mended.SNAPS, NOW + 1)]); S = S[S.game_type == "REG"]; qb = W.pos == "QB"; k = ["player_id", "season", "week"]
    PLAYED = pd.concat([W.loc[qb, k], mended.games(W[~qb], S, G("players/players.csv", "players.csv")).loc[lambda d: d.player_id.isin(ids) & (d.player_id.map(pos_of) != "QB")]])
    rule = lambda last, n: (lambda g, p: (p.reindex(g.index).fillna(0) / g).where(g >= n, 0.0).to_dict())(PLAYED[PLAYED.week <= last].groupby(k[:2]).week.nunique(), W[W.week <= last].groupby(k[:2]).pts.sum()); live, two = rule(99, 8), rule(17, 7)
    g = G("schedules/games.csv", "games.csv"); g = g[(g.game_type == "REG") & g.home_score.notna() & (g.season >= FIRST)]; T = pd.concat([g[["season", "week", k]].rename(columns={k: "team"}) for k in ("home_team", "away_team")]); T["team"] = T.team.replace(TEAM); T = {k: set(v.week) for k, v in T.groupby(["season", "team"])}
    pl = G("players/players.csv", "players.csv")[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id"); ros, inj, snp = {}, {}, {}
    for y in range(2002, NOW + 1):
        r = G(f"weekly_rosters/roster_weekly_{y}.csv", f"roster_week_{y}.csv", usecols=["team", "status", "gsis_id", "week", "game_type", "status_description_abbr"]); r = r[r.gsis_id.isin(ids) & (r.game_type == "REG")]
        r["o"] = r.status_description_abbr.map({"A01": 0, "I01": 1}).fillna(2) if y < 2016 else r.status.map({"ACT": 0, "INA": 1, "RES": 2, "PUP": 2}).fillna(3)
        for x in r.sort_values("o", ascending=False).itertuples(): ros[(x.gsis_id, y, int(x.week))] = (TEAM.get(x.team, x.team), x.status, x.status_description_abbr)
    for y in range(2009, NOW + 1):
        r = G(f"injuries/injuries_{y}.csv", f"injuries_{y}.csv", usecols=["game_type", "week", "gsis_id", "report_status", "practice_status"])
        for x in r[r.gsis_id.isin(ids) & (r.game_type == "REG")].itertuples(): inj[(x.gsis_id, y, int(x.week))] = x.report_status in ("Out", "Doubtful", "Questionable") or str(x.practice_status)[:3] in ("Did", "Lim")
    for y in range(2013, NOW + 1):
        r = G(f"snap_counts/snap_counts_{y}.csv", f"snaps_{y}.csv", usecols=["game_type", "week", "pfr_player_id", "offense_snaps", "offense_pct"]).merge(pl, left_on="pfr_player_id", right_on="pfr_id"); r = r[r.gsis_id.isin(ids) & (r.game_type == "REG")]
        for x in r.itertuples(): snp[(x.gsis_id, y, int(x.week))] = (x.offense_snaps, x.offense_pct)
    by = {k: v.set_index("week") for k, v in W.groupby(["player_id", "season"])}; done = DONE; car = {}
    for (i, y), v in live.items(): car.setdefault(i, []).append((y, v)) if v > 0 and y <= done else None
    for pos, P in D.groupby("pos"):
        rows, weeks, ppg, top = [], [], live if pos == "QB" else two, 18 if pos == "QB" else 17
        for r in P.itertuples():
            me = by.get((r.gsis, r.yr)); home = me.team.mode().iloc[0] if me is not None else r.team; box = []
            for w in range(1, top + 1):
                x = ros.get((r.gsis, r.yr, w)); on = me is not None and w in me.index; tm = me.team[w] if on else x[0] if x else home
                if w not in T.get((r.yr, tm), ()): continue
                i, s = inj.get((r.gsis, r.yr, w), False), snp.get((r.gsis, r.yr, w), (0, 0.0)); st = [float(me.at[w, k]) for k in STAT] if on else [0.0] * len(STAT)
                if on and (pos != "QB" or st[4] + st[5] > 0): b = "P"
                elif on or s[0] > 0: b = "S"
                elif not isinstance(r.gsis, str): b = "B"
                elif r.yr < 2002: b = "U"
                elif x is None: b = "H" if r.rd <= 3 or "P" in [q[0] for q in box[-3:]] or box and box[-1][0] == "H" else "B"
                elif i or r.yr >= 2016 and x[1] in OFF: b = "H"
                else: b = "U" if r.yr < 2009 and x[2] == "I01" else "B"
                box.append((b, st)); weeks.append([r.yr, r.pick, len(box), w, b, round(s[1], 2)] + [round(v, 3) for v in st])
            y = [ppg.get((r.gsis, r.yr + j), 0.0) for j in range(3)]; ok = [r.yr <= done] + [r.yr + j <= done and r.yr < SHUT for j in (1, 2)]; q = sorted(y, reverse=True); hit = q[0] if pos == "QB" else (q[0] + q[1]) / 2
            c = car.get(r.gsis, []) if r.yr < SHUT else []; mk = {"TE": 12, "QB": 20}.get(pos, 14); bst = max(c, key=lambda v: (v[1], -v[0])) if c else (None, 0.0); more = [round(bst[1], 4), bst[0], len(c), sum(v >= mk - 1e-9 for _, v in c)] if r.yr < SHUT else [None] * 4
            rows.append([r.name, r.yr, r.rd, r.pick, r.rank, r.gsis, len(box)] + [round(y[j], 4) if ok[j] else None for j in range(3)] + [round(hit, 4) if all(ok) else None] + [round(live.get((r.gsis, r.yr + j), 0.0), 4) if ok[j] else None for j in range(3)] + more)
        R = pd.DataFrame(rows, columns=["name", "yr", "rd", "pick", "rank", "gsis", "tg", "y1", "y2", "y3", "hit", "l1", "l2", "l3", "best_any", "best_yr", "seasons", "hits"]); R.to_csv(os.path.join(HERE, f"{pos.lower()}_rookies.csv"), index=False)
        pd.DataFrame(weeks, columns=["yr", "pick", "k", "week", "box", "snap", "tgt", "rec", "ryd", "rtd", "car", "att", "pts"]).to_csv(os.path.join(HERE, f"{pos.lower()}_weeks.csv"), index=False)
        m = R.merge(pd.read_csv(os.path.join(HERE, "..", "prospects_v3", f"{pos.lower()}_inputs.csv"))[["yr", "pick", "best_two", "best_any"]].rename(columns={"best_two": "lab", "best_any": "lab_any"}), on=["yr", "pick"]); m = m[m.hit.notna() & m.lab.notna()]
        print(f"{pos}: {len(R)} rookies, {len(weeks)} team games; result against the prospect lab's file: {len(m)} rows, largest gap {(m.hit - m.lab).abs().max():.4f}; best season ever {(m.best_any - m.lab_any).abs().max():.4f}")


if __name__ == "__main__": main()
