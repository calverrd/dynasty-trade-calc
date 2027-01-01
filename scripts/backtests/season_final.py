"""The January guard (Dec 23 2026): a lab that scores anything real stops here until the 2026 regular season is final. "Final" = every regular-season game of that season has a score in
the schedule file, the same rule as build_pick_odds.py, and the file lists all 272 of them (Dec 31, Fable: one that had dropped its unplayed games passed). Tests and --prep / --step0 modes don't call it.
And the files the lab grades from have to hold that whole season (Dec 30, Fable): the lab folders on this Mac were cut to Week 15 by hand, and a cut file beside a finished games.csv would have spent the test's
one run without a word. So each lab names the season files it reads (need), and each of them has to be there with rows for both teams of every game played. The first version looked for four names and
passed over the rest (stats_player_week, nfl_week, inj, ros), and a folder with none of them passed; it also stopped a lab for a file that lab never opens (Fable, Dec 30).
  python3 season_final.py RAW [REPO]     step 1b of JANUARY_PLAN.md: every file build_proj.py reads, any other season file in RAW, and REPO/data/stats; says what is short and stops with an error if anything is"""
import contextlib
import io
import json
import os
import sys

import pandas as pd

SEASON = 2026      # the season January 2027's one-time tests are about; refit.py passes its own (seasons.py DONE)
GAMES = {**{y: 256 for y in range(2011, 2021)}, 2022: 271}      # regular-season games in the schedule file, a season not named here 272 (2022 lost Buffalo at Cincinnati): counted in games.csv, Dec 31 2026
FILES = {"stats": "team", "stats_player_week": "team", "nfl_week": "team", "ep": "posteam", "snaps": "team", "snap_counts": "team", "ros": "team", "roster_week": "team"}      # the season files that have a row for each team in each game it plays, by the names our folders give them (NAME_2026.csv), and the column with the team
WEEKLY = {"inj": "team", "injuries": "team"}      # an injury report: a team may have nobody on it, so it has to have every week, not every team
BUILD = ("stats", "ep", "snaps", "inj", "ros")      # what build_proj.py reads
SAME = {"LA": "LAR", "JAC": "JAX", "WSH": "WAS", "OAK": "LV", "SD": "LAC", "STL": "LAR"}


def is_final(games, season=SEASON, made=False):
    """every game of it has a score, and the file lists them all. made: a made-up schedule (a folder marked PRACTICE.txt) may be short"""
    g = games[(games.game_type == "REG") & (games.season == season)]
    return len(g) >= (1 if made else GAMES.get(season, 272)) and bool(g.home_score.notna().all())


def played(games, season=SEASON):
    """(team, week) of every game that has been played"""
    g = games[(games.game_type == "REG") & (games.season == season) & games.home_score.notna()]; c = lambda t: SAME.get(t, t)
    return {(c(t), int(w)) for a in ("home_team", "away_team") for t, w in zip(g[a], g.week)}


def short(have, want, name):
    """what a file is missing, in words; "" if nothing. have, want: sets of (team, week)"""
    no = sorted(want - have, key=lambda x: (x[1], x[0]))
    return "" if not no else f"{name} has nothing for {len(no)} of {len(want)} team games ({', '.join(f'{t} Week {w}' for t, w in no[:4])}{' ...' if len(no) > 4 else ''})"


def holes(raw, games, need, season=SEASON):
    """RAW's season files against the games played. need: the names the lab reads, "a|b" where it opens the first of the two it finds"""
    out, want = [], played(games, season)
    for n in need:
        names = n.split("|"); unknown = [f for f in names if f not in FILES and f not in WEEKLY]
        if unknown: raise ValueError(f"season_final.py doesn't know the file {unknown[0]}_{season}.csv: add it to FILES")
        f = next((f for f in names if os.path.exists(os.path.join(raw, f"{f}_{season}.csv"))), None)
        if f is None: out.append(" or ".join(f"{f}_{season}.csv" for f in names) + f" isn't in {raw}"); continue
        col = {**FILES, **WEEKLY}[f]; d = pd.read_csv(os.path.join(raw, f"{f}_{season}.csv"), usecols=[col, "week"], low_memory=False).dropna(); weeks = {int(w) for w in d.week}
        have = {(t, w) for t, w in want if w in weeks} if f in WEEKLY else {(SAME.get(t, t), int(w)) for t, w in zip(d[col], d.week)}; out.append(short(have, want, f"{f}_{season}.csv"))
    return [x for x in out if x]


def thin(Z, name, games, season=SEASON):
    """a lab that grades from rows it made earlier (a .pkl): the rows themselves have to hold every week that was played, none of them thin. games: what require_final gave back. What is wrong, in words; "" if nothing"""
    n = Z[Z.season == season].groupby("week").size().reindex(sorted({w for _, w in played(games, season)}), fill_value=0); few = n[(n == 0) | (n < n.median() / 2)]
    return "" if len(few) == 0 else f"{name} is short of rows in {season} Week " + ", ".join(map(str, few.index)) + ": build it again"


def site_holes(repo, games, season=SEASON):
    """the page's own season file"""
    d = json.load(open(os.path.join(repo, "data", "stats", f"{season}.json"))); w, t = d["cols"].index("w"), d["cols"].index("tm")
    x = short({(SAME.get(r[t], r[t]), int(r[w])) for p in d["players"].values() for r in p["rows"]}, played(games, season), f"data/stats/{season}.json"); return [x] if x else []


def require_final(path, need, season=SEASON, repo=None):
    """path: RAW/games.csv. need: the season files this lab reads from the same folder, () if it reads none there. repo: for a lab that grades from the page's own stats file"""
    g = pd.read_csv(path, low_memory=False); d = os.path.dirname(os.path.abspath(path))
    if not is_final(g, season, os.path.exists(os.path.join(d, "PRACTICE.txt"))):
        sys.exit(f"The {season} regular season isn't final in {path}, or its schedule doesn't list every game: this lab doesn't score anything before then (PLAN.md).")
    bad = holes(d, g, need, season) + (site_holes(repo, g, season) if repo else [])
    if bad:
        sys.exit("Not the whole season: " + "; ".join(bad) + ". Get the files again (JANUARY_PLAN.md, step 1a).")
    return g


def made(raw):
    """a folder of made-up results"""
    return os.path.exists(os.path.join(raw, "PRACTICE.txt"))


def tell(out, lines):
    """a one-time test's printout: on file first, on the screen after. Said as it went, a test that stopped near its end had shown its verdict, left no mark of it, and would have been read again (Fable, Jan 1 2027). So its lines are kept until the last one is worked out"""
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t = "\n".join(lines) + "\n"
    with open(out + ".part", "w", encoding="utf-8") as f: f.write(t)
    os.replace(out + ".part", out)      # all of it or none: half a file would have said "read already" with the verdict missing
    print(t, end="", flush=True)


def read_once(out, *raws):
    """a test that is read one time (Fable, Dec 31 2026: run again after the refit, which counts a game another way, it would have written a second answer over the first). Stops when its printout is on file, and when a folder it reads from holds made-up results, which would have been filed as the real read"""
    for raw in raws:
        if made(raw): sys.exit(f"{raw} holds made-up results (PRACTICE.txt): this test is read once, on real ones")
    if os.path.exists(out): sys.exit(f"read already: {out}. This test is read once")


@contextlib.contextmanager
def once(out, *raws):
    """read_once and tell for a lab that prints as it goes: what it prints inside is kept, filed when it ends well, and shown after that. Stopped, it shows nothing of its answer, only the error"""
    read_once(out, *raws); b = io.StringIO()
    with contextlib.redirect_stdout(b): yield
    tell(out, b.getvalue().rstrip("\n").split("\n"))


def opened():
    """the three graders open_2024.py runs in its scratch copy stop outside it: their rule for a game is the one they were filed with, and only that copy has the class worked out by it"""
    if os.environ.get("OPEN_2024") != "1": sys.exit("run open_2024.py RAW: it works the class of 2024 out by the rule this test was filed with, and runs this once")


def last_week(raw, need=BUILD, season=SEASON):
    """how far the December labs that stop at Week 15 may read that season: 18 once RAW has it final and whole, else 15 as filed. No RAW: 15"""
    p = os.path.join(raw or "", "games.csv")
    if not raw or not os.path.exists(p):
        return 15
    g = pd.read_csv(p, low_memory=False)
    return 18 if is_final(g, season) and not holes(raw, g, need, season) else 15


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    raw, repo = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None; need = BUILD + tuple(f for f in FILES if f not in BUILD and os.path.exists(os.path.join(raw, f"{f}_{SEASON}.csv")))
    require_final(os.path.join(raw, "games.csv"), need, repo=repo); print(f"{SEASON} is final and whole in {raw} ({', '.join(f'{f}_{SEASON}.csv' for f in need)})" + (f" and in {repo}/data/stats" if repo else ""))


if __name__ == "__main__":
    main()
