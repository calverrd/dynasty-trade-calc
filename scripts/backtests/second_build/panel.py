"""Trade half, shared: every player's seasons and rookie-year games from the raw files (nflverse weekly stats, snap counts, draft picks).
A game = a week with a pass, a carry, a target, a catch or a point (the page: "games with a touch (a stat line)"). PPG in PPR; tight ends 1.5 a catch and passers 6 a passing touchdown wherever the site's marks say so (NUMBERS N28, N48)."""
import collections, datetime
from common import *
import weekly as W
MARK = dict(QB=20, RB=15, WR=14, TE=12); START = dict(QB=16, RB=12, WR=12, TE=10)               # N28
FIRST = dict(QB=2011, RB=2011, WR=2011, TE=2013); LAST = 2023                                    # N21


def _load():
    S = collections.defaultdict(dict); L = collections.defaultdict(list)
    for y in range(1999, NOW + 1):
        for r in rows(f"stats_{y}.csv"):
            if r["season_type"] != "REG" or r["position_group"] not in ("QB", "RB", "WR", "TE") and num(r["targets"]) + num(r["carries"]) + num(r["attempts"]) == 0: continue
            a = W.points(r)[0]; t, c, p = num(r["targets"]), num(r["carries"]), num(r["attempts"]); rec = num(r["receptions"])
            if t + c + p + rec == 0 and a == 0: continue
            L[r["player_id"]].append(dict(y=y, w=int(r["week"]), tm=tm(r["team"]), pos=r["position"], ppr=a, te=a + .5 * rec, six=a + 2 * num(r["passing_tds"]), tgt=t, rec=rec, ry=num(r["receiving_yards"]), rtd=num(r["receiving_tds"]), touch=t + c + p + rec > 0, qb=p + c > 0))
    return dict(L)


GAMES = W.cached("career_games", _load); PTS = dict(QB="six", RB="ppr", WR="ppr", TE="te")


def seasons(pid, pos):
    """{year: (games, points a game)} in the site's scoring for his position"""
    o = collections.defaultdict(list)
    for g in GAMES.get(pid, []):
        if pos != "QB" or g["qb"]: o[g["y"]].append(g[PTS[pos]])
    return {y: (len(v), sum(v) / len(v)) for y, v in o.items()}


def best(pid, pos, years, least=8):
    """his best season of those years with 8+ games, or None"""
    v = [p for y, (n, p) in seasons(pid, pos).items() if y in years and n >= least]; return max(v) if v else None


def people():
    """{gsis: dict(name, born, first season, pick)}"""
    o = {}
    for r in rows("players.csv"):
        if r["gsis_id"]: o[r["gsis_id"]] = dict(name=r["display_name"], born=r["birth_date"] if r["birth_date"] not in ("", "NA") else None, first=int(float(r["rookie_season"])) if r["rookie_season"] not in ("", "NA") else None, pos=r["position"], yr=int(float(r["draft_year"])) if r["draft_year"] not in ("", "NA") else None, pick=int(float(r["draft_pick"])) if r["draft_pick"] not in ("", "NA") else None)
    return o


def drafted():
    """{(year, overall pick): (gsis, position, name)}, from the draft file, gaps filled from the player file"""
    P = people(); by = {(p["yr"], p["pick"]): g for g, p in P.items() if p["yr"] and p["pick"]}; o = {}
    for r in rows("draft_picks.csv"):
        y, k = int(r["season"]), int(r["pick"])
        if y >= 2011: g = r["gsis_id"] if r["gsis_id"] not in ("", "NA") else by.get((y, k)); o[(y, k)] = (g, r["position"], r["pfr_player_name"])
    for (y, k), g in by.items():
        if y >= 2011: o.setdefault((y, k), (g, P[g]["pos"], P[g]["name"]))
    return o


def age(born, y, m, d):
    """whole years on that day"""
    b = datetime.date.fromisoformat(born); return y - b.year - ((m, d) < (b.month, b.day))


_first = {}


def people_first(g):
    """his first NFL season"""
    if not _first: _first.update({k: v["first"] or v["yr"] or 9999 for k, v in people().items()})
    return _first.get(g, 9999)
