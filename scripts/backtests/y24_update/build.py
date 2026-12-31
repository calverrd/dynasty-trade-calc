"""Years 1 to 4 of every drafted rookie, one row a team game: did he play, and what did he score (PLAN.md, J88).

    python3 build.py RAW OUT              # RAW: the lab's nflverse files (nfl_week_, roster_week_, injuries_, snaps_ by year, games.csv, players.csv); OUT/rows.csv. Classes 2011-2022, seasons to 2025
    python3 build.py RAW OUT --jan        # January 2027 only: the class of 2023 as well (its Year 4 is 2026). Stops unless the season of 2026 is final and whole

It reads nothing from the web. The rules for a game are the rookie lab's (../rookies_v2/build.py): P he has a stat line (QB: he threw or ran), S on the field without one, H out hurt, ill or suspended, B healthy and not used, U can't tell.
Year 1 has to come out exactly as that lab has it (<pos>_weeks.csv), and the four seasons' points a game as <pos>_rookies.csv and year4.csv have them, or it stops: that is the check on this file.
One rule differs after Year 1: a man on no roster that week was "hurt" for a rookie picked in rounds 1-3. Later that isn't so: he is hurt only if he was playing or hurt just before, otherwise he is out of work, which counts like a game he wasn't used in.
row: 1 when the week has a stat line at all (what the season rule counts). pts: PPR; TE 1.5 a catch; QB 6-point passing touchdowns.
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(HERE, "..", "rookies_v2"); sys.path.insert(0, V2)
from build import OFF, TEAM
FIRST, POS = 2011, ("WR", "RB", "TE", "QB"); GATE = {"QB": 8}      # games that make a season: 7 in weeks 1-17, QB 8 in any week (rookies_v2/forms.py SPEC)


def main(raw, out, last, end):
    D = pd.read_csv(os.path.join(raw, "draft_picks.csv")); team0 = {(a, int(b)): TEAM.get(c, c) for a, b, c in zip(D.season, D.pick, D.team)}      # the team that drafted him: where his Year 1 games are counted if he never played
    R = pd.concat([pd.read_csv(os.path.join(V2, f"{p.lower()}_rookies.csv")).assign(pos=p) for p in POS]); R = R[R.yr.between(FIRST, last)].reset_index(drop=True); ids = set(R.gsis.dropna()); pos_of = dict(zip(R.gsis, R.pos)); G = lambda n, **k: pd.read_csv(os.path.join(raw, n), low_memory=False, **k); years = range(FIRST, end + 1)
    c = ["player_id", "season", "week", "season_type", "team", "receptions", "carries", "attempts", "passing_tds", "fantasy_points_ppr"]; W = pd.concat([G(f"nfl_week_{y}.csv", usecols=c) for y in years]); W = W[(W.season_type == "REG") & W.player_id.isin(ids)].copy(); W["team"] = W.team.replace(TEAM); W[c[5:]] = W[c[5:]].fillna(0); q = W.player_id.map(pos_of); W["pts"] = W.fantasy_points_ppr + np.where(q == "TE", .5 * W.receptions, np.where(q == "QB", 2 * W.passing_tds, 0.0))
    g = G("games.csv"); g = g[(g.game_type == "REG") & g.home_score.notna() & g.season.between(FIRST, end)]; T = pd.concat([g[["season", "week", k]].rename(columns={k: "team"}) for k in ("home_team", "away_team")]); T["team"] = T.team.replace(TEAM); T = {k: set(v.week) for k, v in T.groupby(["season", "team"])}
    pl = G("players.csv")[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id"); ros, inj, snp = {}, {}, {}
    for y in years:
        r = G(f"roster_week_{y}.csv", usecols=["team", "status", "gsis_id", "week", "game_type", "status_description_abbr"]); r = r[r.gsis_id.isin(ids) & (r.game_type == "REG")]; r["o"] = r.status_description_abbr.map({"A01": 0, "I01": 1}).fillna(2) if y < 2016 else r.status.map({"ACT": 0, "INA": 1, "RES": 2, "PUP": 2}).fillna(3)
        for x in r.sort_values("o", ascending=False).itertuples(): ros[(x.gsis_id, y, int(x.week))] = (TEAM.get(x.team, x.team), x.status, x.status_description_abbr)
        r = G(f"injuries_{y}.csv", usecols=["game_type", "week", "gsis_id", "report_status", "practice_status"])
        for x in r[r.gsis_id.isin(ids) & (r.game_type == "REG")].itertuples(): inj[(x.gsis_id, y, int(x.week))] = x.report_status in ("Out", "Doubtful", "Questionable") or str(x.practice_status)[:3] in ("Did", "Lim")
        if y >= 2013:
            r = G(f"snaps_{y}.csv", usecols=["game_type", "week", "pfr_player_id", "offense_snaps", "offense_pct"]).merge(pl, left_on="pfr_player_id", right_on="pfr_id"); r = r[r.gsis_id.isin(ids) & (r.game_type == "REG")]
            for x in r.itertuples(): snp[(x.gsis_id, y, int(x.week))] = (x.offense_snaps, x.offense_pct)
    by = {k: v.set_index("week") for k, v in W.groupby(["player_id", "season"])}; rows = []
    for r in R.itertuples():
        home, top = team0[(r.yr, r.pick)], 18 if r.pos == "QB" else 17
        for s in (1, 2, 3, 4):
            y = r.yr + s - 1; me = by.get((r.gsis, y)); mine = [ros[(r.gsis, y, w)][0] for w in range(1, 19) if (r.gsis, y, w) in ros]; home = me.team.mode().iloc[0] if me is not None else pd.Series(mine).mode().iloc[0] if mine and s > 1 else home; box = []
            for w in range(1, top + 1):
                x = ros.get((r.gsis, y, w)); on = me is not None and w in me.index; tm = me.team[w] if on else x[0] if x else home
                if w not in T.get((y, tm), ()): continue
                i, sn = inj.get((r.gsis, y, w), False), snp.get((r.gsis, y, w), (0, 0.0)); recent = "P" in box[-3:] or bool(box) and box[-1] == "H"
                if on and (r.pos != "QB" or me.at[w, "carries"] + me.at[w, "attempts"] > 0): b = "P"
                elif on or sn[0] > 0: b = "S"
                elif not isinstance(r.gsis, str): b = "B"
                elif x is None: b = "H" if (s == 1 and r.rd <= 3) or recent else "B"
                elif i or y >= 2016 and x[1] in OFF: b = "H"
                else: b = "B"
                box.append(b); rows.append((r.pos, r.yr, r.pick, s, len(box), w, b, int(on), round(sn[1], 2), round(float(me.at[w, "pts"]), 3) if on else 0.0))
    return R, pd.DataFrame(rows, columns=["pos", "yr", "pick", "s", "k", "week", "box", "row", "snap", "pts"])


def seasons(B):
    """points a game by the season rule, Years 1-4: {(pos, yr, pick): [y1, y2, y3, y4]}, 0 for a season with too few games"""
    g = B[B.row == 1].groupby(["pos", "yr", "pick", "s"]).pts.agg(["size", "sum"]); o = {k: [0.0] * 4 for k in B[["pos", "yr", "pick"]].drop_duplicates().itertuples(index=False, name=None)}
    for (p, y, k, s), n, t in g.itertuples(): o[(p, y, k)][s - 1] = t / n if n >= GATE.get(p, 7) else 0.0
    return o


def check(R, B):
    for p in POS:
        a = B[(B.pos == p) & (B.s == 1)][["yr", "pick", "k", "week", "box", "snap", "pts"]].reset_index(drop=True); b = pd.read_csv(os.path.join(V2, f"{p.lower()}_weeks.csv")); b = b[b.yr.between(FIRST, R.yr.max())][a.columns].reset_index(drop=True); s = ["yr", "pick", "k"]; a, b = (x.sort_values(s).reset_index(drop=True) for x in (a, b))
        assert len(a) == len(b) and (a.box == b.box).all() and np.abs(a[["week", "snap", "pts"]].values - b[["week", "snap", "pts"]].values).max() < 2e-3, f"{p}: Year 1 isn't what the rookie lab has"
    Y4 = pd.read_csv(os.path.join(V2, "year4.csv")).set_index(["pos", "yr", "pick"]).y4.to_dict(); S = seasons(B); gap = 0.0
    for r in R.itertuples():
        k = (r.pos, r.yr, r.pick); want = [r.y1, r.y2, r.y3, Y4.get(k, np.nan)]; have = S[k]; gap = max([gap] + [abs(a - b) for a, b in zip(want, have) if pd.notna(a) and pd.notna(b)])
    assert gap < 2e-3, f"the seasons aren't what the rookie lab has: {gap}"
    print(f"Year 1 game by game and the seasons of Years 1-4 match the rookie lab's files (largest gap {gap:.4f} points a game)")


if __name__ == "__main__":
    RAW, OUT = sys.argv[1:3]; jan = "--jan" in sys.argv
    if jan:
        sys.path.insert(0, os.path.join(HERE, "..")); from season_final import require_final; require_final(RAW, ("nfl_week", "roster_week", "injuries", "snaps"))
    R, B = main(RAW, OUT, 2023 if jan else 2022, 2026 if jan else 2025); check(R, B); B.to_csv(os.path.join(OUT, "rows.csv"), index=False); n = B.drop_duplicates(["pos", "yr", "pick"]).groupby("pos").size().to_dict(); print(f"{len(B)} team games of {sum(n.values())} men {n}, classes {B.yr.min()}-{B.yr.max()}"); print(B[B.s > 1].groupby(["s", "box"]).size().unstack().to_string())
