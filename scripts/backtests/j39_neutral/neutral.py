"""J39: games at a neutral site, and the roof they were really played under. fix(games) changes a schedule frame in place and returns the rows it changed.
  neutral = 1 where location is "Neutral": the listed home team wasn't at home, so neither side gets the home edge (the caller sets is_home from it).
  roof: from scripts/proj/stadiums.json by stadium. A retractable roof keeps the schedule file's open / closed. A stadium that isn't in the list keeps the file's roof, and is returned in `unknown`.
2025: nflverse lists the home team's own US stadium for all seven games abroad, so the real ones are given by hand here (the league's schedule; Madrid's roof from the game book: "Retractable Roof - Closed")."""
import json
import os

REAL_2025 = {   # (season, week, listed home team): (where it was played, roof as nflverse would write it)
    (2025, 1, "LAC"): ("Arena Corinthians, Sao Paulo", "outdoors"), (2025, 4, "PIT"): ("Croke Park, Dublin", "outdoors"),
    (2025, 5, "CLE"): ("Tottenham Hotspur Stadium, London", "outdoors"), (2025, 6, "NYJ"): ("Tottenham Hotspur Stadium, London", "outdoors"),
    (2025, 7, "JAX"): ("Wembley Stadium, London", "outdoors"), (2025, 10, "IND"): ("Olympiastadion, Berlin", "outdoors"),
    (2025, 11, "MIA"): ("Santiago Bernabeu, Madrid", "closed"),
}
INDOOR = ("dome", "closed")   # build_proj.py's is_dome


def stadiums(path=None):
    here = os.path.dirname(os.path.abspath(__file__))
    for p in ([path] if path else [os.path.join(here, "stadiums.json"), os.path.join(here, "../../proj/stadiums.json")]):
        if os.path.exists(p):
            return json.load(open(p))
    raise FileNotFoundError("stadiums.json")


def true_roof(r, S):
    """(roof, known) for one neutral game."""
    hand = REAL_2025.get((int(r.season), int(r.week), r.home_team))
    if hand:
        return hand[1], True
    kind = (S["ids"].get(S["by_name"].get(r.stadium, r.stadium_id)) or [None] * 3)[2]
    if kind is None:
        return r.roof, False
    if kind == "retractable":
        return r.roof, True
    return ("dome" if kind == "dome" else "outdoors"), True


def fix(games, S=None):
    S = S or stadiums()
    games["neutral"] = (games["location"] == "Neutral").astype(float)
    changed, unknown = [], []
    for i, r in games[games.neutral == 1].iterrows():
        roof, known = true_roof(r, S)
        if not known:
            unknown.append((int(r.season), int(r.week), r.home_team, r.stadium))
        elif (roof in INDOOR) != (r.roof in INDOOR):
            changed.append((int(r.season), int(r.week), r.home_team, r.stadium, r.roof, roof))
        games.loc[i, "roof"] = roof
    return changed, unknown
