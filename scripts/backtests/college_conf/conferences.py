"""Which conference every college team was in, seasons 2010 to 2022, and how good each team and conference was.

    python3 conferences.py RAW        # the checks; RAW holds cfb_schedule_<year>.csv, 2008 to 2022

The schedule files mark conference games from 2014 on: teams joined by such games are one conference. For 2010 to 2013 the mark is empty, so the lists are typed below and checked against the schedules
(every team of a big conference must have played at least 7 games against the others on its list, every other at least 6).
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "predraft"))
ANCHOR = {"SEC": "Alabama Crimson Tide", "Big Ten": "Ohio State Buckeyes", "ACC": "Clemson Tigers", "Big 12": "Oklahoma Sooners", "Pac-12": "Oregon Ducks", "American": "Tulane Green Wave", "Mountain West": "San Diego State Aztecs", "C-USA": "UTEP Miners",
          "MAC": "Ohio Bobcats", "Sun Belt": "Troy Trojans"}
SIZE = {"SEC": {14}, "Big Ten": {14}, "ACC": {14, 15}, "Big 12": {10}, "Pac-12": {12}}      # 15: Notre Dame played the ACC's schedule in 2020
POWER = ("SEC", "Big Ten", "ACC", "Big 12", "Pac-12", "Big East", "Notre Dame")             # the leagues with a place in the big bowls by right (the Big East until 2013), and Notre Dame
SHORT = {"SEC": "Alabama,Arkansas Raz,Auburn,Florida Gat,Georgia Bull,Kentucky,LSU,Mississippi State,Ole Miss,South Carolina,Tennessee,Vanderbilt", "Big Ten": "Illinois,Indiana,Iowa Haw,Michigan Wol,Michigan State,Minnesota,Northwestern,Ohio State,Penn State,Purdue,Wisconsin",
         "ACC": "Boston College,Clemson,Duke,Florida State,Georgia Tech,Maryland,Miami Hur,North Carolina Tar,NC State,Virginia Cav,Virginia Tech,Wake Forest",
         "Big 12": "Baylor,Colorado Buff,Iowa State,Kansas Jay,Kansas State,Missouri,Nebraska,Oklahoma Soo,Oklahoma State,Texas Long,Texas A&M,Texas Tech",
         "Pac-12": "Arizona Wild,Arizona State,California,Oregon Ducks,Oregon State,Stanford,UCLA,USC,Washington Hus,Washington State", "Big East": "Cincinnati,Connecticut,Louisville,Pittsburgh,Rutgers,South Florida,Syracuse,West Virginia",
         "Mountain West": "Air Force,BYU,Colorado State,New Mexico Lob,San Diego State,TCU,UNLV,Utah Utes,Wyoming", "WAC": "Boise State,Fresno State,Hawai'i,Idaho Van,Louisiana Tech,Nevada,New Mexico State,San Jose State,Utah State",
         "C-USA": "East Carolina,Marshall,Memphis,Southern Miss,UAB,UCF,Houston,Rice,SMU,Tulane,Tulsa,UTEP", "MAC": "Akron,Bowling Green,Buffalo,Kent State,Miami (OH),Ohio Bob,Temple,Ball State,Central Michigan,Eastern Michigan,Northern Illinois,Toledo,Western Michigan",
         "Sun Belt": "Arkansas State,Florida Atlantic,Florida Intl,Louisiana Ragin,Louisiana Monroe,Middle Tennessee,North Texas,Troy,Western Kentucky"}      # season 2010
MOVES = {2011: {"Nebraska": "Big Ten", "Colorado Buff": "Pac-12", "Utah Utes": "Pac-12", "BYU": None, "Boise State": "Mountain West"},
         2012: {"Missouri": "SEC", "Texas A&M": "SEC", "TCU": "Big 12", "West Virginia": "Big 12", "Temple": "Big East", "Fresno State": "Mountain West", "Hawai'i": "Mountain West", "Nevada": "Mountain West", "Massachusetts": "MAC", "South Alabama": "Sun Belt", "Texas State": "WAC", "UT San Antonio": "WAC"},
         2013: {"Pittsburgh": "ACC", "Syracuse": "ACC", **{t: "American" for t in ("Cincinnati", "Connecticut", "Louisville", "Rutgers", "South Florida", "Temple", "Houston", "Memphis", "SMU", "UCF")}, "San Jose State": "Mountain West", "Utah State": "Mountain West",
                **{t: "C-USA" for t in ("Florida Atlantic", "Florida Intl", "Louisiana Tech", "Middle Tennessee", "North Texas", "UT San Antonio")}, "Texas State": "Sun Belt", "Georgia State": "Sun Belt", "Idaho Van": None, "New Mexico State": None}}


def games(raw, first=2008, last=2022):
    G = pd.concat([pd.read_csv(os.path.join(raw, f"cfb_schedule_{y}.csv"), low_memory=False, usecols=["game_id", "season", "home_id", "away_id", "home_team", "away_team", "home_score", "away_score", "neutral_site", "conference_competition"]) for y in range(first, last + 1)], ignore_index=True)
    G = G[G.home_score.notna() & G.away_score.notna() & (G.home_score + G.away_score > 0)].reset_index(drop=True); N = pd.concat([G[["home_id", "home_team"]].set_axis(["i", "n"], axis=1), G[["away_id", "away_team"]].set_axis(["i", "n"], axis=1)])
    one = N.groupby("i").n.agg(lambda x: x.value_counts().index[0]); G.attrs["named"] = {n: one[i] for i, n in N.drop_duplicates().itertuples(index=False)}; G["home_team"], G["away_team"] = G.home_id.map(one), G.away_id.map(one)      # one name a school: some were renamed
    return G


def big(G):
    """season -> the teams of the top division: 8 or more of their games on file (2020: as in 2019 or 2021)"""
    n = pd.concat([G[["season", "home_team"]].set_axis(["y", "t"], axis=1), G[["season", "away_team"]].set_axis(["y", "t"], axis=1)]).value_counts(); out = {}
    for (y, t), k in n.items():
        if k >= 8: out.setdefault(y, set()).add(t)
    out[2020] = {t for (y, t), k in n.items() if y == 2020 and t in out[2019] | out[2021]}; return {y: sorted(v) for y, v in out.items()}


def typed(y, teams):
    """the typed lists for one of the seasons 2010-2013, by full team name"""
    at = {t: c for c, v in SHORT.items() for t in v.split(",")}
    for z in range(2011, y + 1): at.update(MOVES[z])
    out = {}
    for t, c in at.items():
        m = [x for x in teams if x.startswith(t)]; assert len(m) == 1, (y, t, m)
        if c: out[m[0]] = c
    return out


def linked(g):
    """teams joined by games marked as conference games"""
    up = {}
    def top(x):
        up.setdefault(x, x)
        while up[x] != x: x = up[x]
        return x
    for a, b in zip(g.home_team, g.away_team): up[top(a)] = top(b)
    name = {top(t): c for c, t in ANCHOR.items() if t in up}; assert len(name) == len([t for t in ANCHOR.values() if t in up]), "two conferences came out as one"
    return {t: name[top(t)] for t in up if top(t) in name}


def members(G):
    """(season, team) -> conference, 2010-2022; a team in no conference isn't in it"""
    out = {}
    for y in range(2010, 2023):
        g = G[G.season == y]; n = pd.concat([g.home_team, g.away_team]).value_counts(); m = typed(y, list(n[n >= 8].index)) if y < 2014 else linked(g[g.conference_competition.astype(str).str.lower() == "true"]); out.update({(y, t): c for t, c in m.items()})
    return out


def ratings(G):
    """(season, team) -> points better than an average team, and the mean rating of the teams it faced; the site's own method (wr_model.schedule_ratings: ridge 1, margins cut at 28, a home edge; NUMBERS R29)"""
    R, O = {}, {}
    for y, g in G.groupby("season"):
        ix = pd.Index(sorted(set(g.home_team) | set(g.away_team))); n, r = len(ix), np.arange(len(g)); X = np.zeros((len(g), n + 1)); X[r, ix.get_indexer(g.home_team)] = 1; X[r, ix.get_indexer(g.away_team)] = -1
        X[:, n] = np.where(g.neutral_site.astype(str).str.lower() == "true", 0, 1); q = np.linalg.solve(X.T @ X + np.eye(n + 1), X.T @ np.clip((g.home_score - g.away_score).values.astype(float), -28, 28))[:n]; q = dict(zip(ix, q)); o = {}
        for h, a in zip(g.home_team, g.away_team): o.setdefault(h, []).append(q[a]); o.setdefault(a, []).append(q[h])
        R.update({(y, t): v for t, v in q.items()}); O.update({(y, t): float(np.mean(v)) for t, v in o.items()})
    return R, O


def check(G, M, R, O):
    bad = []
    for y in range(2010, 2023):
        g = G[G.season == y]; c = {t: k for (z, t), k in M.items() if z == y}; same = [bool(c.get(a)) and c.get(a) == c.get(b) for a, b in zip(g.home_team, g.away_team)]; n = pd.concat([g.home_team[same], g.away_team[same]]).value_counts(); size = pd.Series(c).value_counts()
        for t, k in c.items():
            need = 7 if k in POWER and k != "Big East" else 6
            if y != 2020 and n.get(t, 0) < need: bad.append((y, t, k, int(n.get(t, 0))))
        if y >= 2014: bad += [(y, k, int(size[k])) for k, v in SIZE.items() if size[k] not in v]
        print(y, " ".join(f"{k} {size[k]} ({np.mean([R[y, t] for t in c if c[t] == k]):+.1f})" for k in size.index))
    import wr_model; W = wr_model.schedule_ratings(G); ids = {**dict(zip(zip(G.season, G.home_team), G.home_id)), **dict(zip(zip(G.season, G.away_team), G.away_id))}
    gap = max(abs(W[y, ids[y, t]] - v) for (y, t), v in O.items()); print(f"schedule strength against the site's own function: largest gap {gap:.6f}"); assert gap < 1e-6; return bad


if __name__ == "__main__":
    G = games(os.path.abspath(sys.argv[1])); M = members(G); R, O = ratings(G); bad = check(G, M, R, O); print("fail:" if bad else "every team played its conference", bad[:20]); sys.exit(bool(bad))
