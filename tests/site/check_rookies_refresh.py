"""Self-test of the Rookies 2.0 Beta's schedule check (scripts/backtests/rookies_v2/refresh.py), from Fable's review (Dec 22 2026). Made-up files only, no network, no pandas.
The page was first built with a weekly file from Monday night and a schedule from Tuesday morning, so two teams' rookies counted as not playing. Each case has to be caught, and the first guard (compare with the live rookie file) is run beside it:
  1. everything in: no gap, the right game count and week
  2. a finished game with no stats: both teams named. The first guard says nothing when the live file shares the gap, or is on another week
  3. a game only partly in: too few stat rows, or enough rows whose points don't reach the final score (Fable's second read: a row count alone lets half a game through); snap counts or a roster missing, or down to a row: each named
  4. a week with a game still to play: said so. A game called off holds its week the same way, until the schedule drops it
  5. old team codes and playoff rows: no false alarm, no false comfort
  6. the page's own data: its season and week, and the week files it was built from, are the ones the check passed on; a changed file or another week is refused
usage: python3 tests/site/check_rookies_refresh.py [repo root]"""
import csv, json, os, shutil, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."); LAB = os.path.join(ROOT, "scripts", "backtests", "rookies_v2"); sys.path.insert(0, LAB)
import refresh as R  # noqa: E402
PTS = ["rushing_tds", "receiving_tds", "special_teams_tds", "def_tds", "fumble_recovery_tds", "fg_made", "pat_made", "rushing_2pt_conversions", "receiving_2pt_conversions", "def_safeties"]; FULL = {"receiving_tds": 2, "pat_made": 2, "fg_made": 2}      # 20 points, every team's score here

res = []
def ok(msg, cond, extra=""): res.append(bool(cond)); print(f"{'ok  ' if cond else 'FAIL'} {msg}{'' if cond or not extra else ' :: ' + str(extra)}")


def made_up(stats=(), snaps=(), roster=(), open_games=(), code=None, few=None, post=(), half=(), one=(), dropped=()):
    """a season of two weeks and four teams, every score 20-20. stats / snaps / roster: (week, team) left out; few: {(week, team): stat rows}; post: (week, team) whose rows are playoff rows; half: (week, team) with every row but half the points;
    one: (file, week, team) down to one row; dropped: (week, home team) of a game the schedule no longer has"""
    d = tempfile.mkdtemp(); code = code or {}; games = [(1, "KC", "NE"), (1, "LV", "DAL"), (2, "NE", "KC"), (2, "DAL", "LV")]
    def put(f, head, rows):
        with open(os.path.join(d, f), "w", newline="") as h: w = csv.writer(h); w.writerow(head); w.writerows(rows)
    left = [(w, a, b) for w, a, b in games if (w, a) not in dropped]; score = lambda w, a: "" if (w, a) in open_games else 20
    put("games.csv", ["season", "game_type", "week", "home_team", "home_score", "away_team", "away_score"], [[2026, "REG", w, code.get(a, a), score(w, a), code.get(b, b), score(w, a)] for w, a, b in left] + [[2026, "WC", 19, "KC", 20, "NE", 20], [2025, "REG", 1, "SEA", 20, "SF", 20]])
    off = {(w, t) for w, a, b in games if (w, a) in open_games or (w, a) in dropped for t in (a, b)}; tw = [(w, t) for w, a, b in games for t in (a, b) if (w, t) not in off]; line = lambda w, t, i: [(FULL.get(c, 0) // (2 if (w, t) in half else 1)) if i == 0 else "" for c in PTS]
    put("nfl_week_2026.csv", ["week", "team", "season_type"] + PTS, [[w, t, "POST" if (w, t) in post else "REG"] + line(w, t, i) for w, t in tw if (w, t) not in stats for i in range((few or {}).get((w, t), 25))])
    put("snaps_2026.csv", ["week", "team", "game_type"], [[w, t, "REG"] for w, t in tw if (w, t) not in snaps for _ in range(1 if ("snaps", w, t) in one else 40)]); put("roster_week_2026.csv", ["week", "team", "game_type"], [[w, t, "REG"] for w, t in tw if (w, t) not in roster for _ in range(1 if ("roster", w, t) in one else 53)]); return d


first_guard = lambda live_week, live_games, week, games: "not run" if live_week != week else [n for n in games if live_games.get(n, 0) > games[n]]      # make_beta_json.py's first version
n, week, miss, part = R.gaps(made_up(), 2026); ok(f"1. everything in: {n} games through week {week}, nothing missing", (n, week, miss, part) == (4, 2, [], []), (n, week, miss, part))
gone = [(2, "KC"), (2, "NE")]; miss = R.gaps(made_up(stats=gone), 2026)[2]; ok("2. a finished game with no stats: both teams are named", miss == [(2, "KC", "stats"), (2, "NE", "stats")], miss)
ok("2. the first guard says nothing when the live file shares the gap", first_guard(2, {"a rookie": 1}, 2, {"a rookie": 1}) == []); ok("2. and doesn't run when the live file is a week behind", first_guard(1, {"a rookie": 1}, 2, {"a rookie": 1}) == "not run"); ok("2. it did catch a live file that had the game", first_guard(2, {"a rookie": 2}, 2, {"a rookie": 1}) == ["a rookie"])
miss = R.gaps(made_up(few={(2, "DAL"): 8}), 2026)[2]; ok("3. a game only partly in (8 stat rows)", miss == [(2, "DAL", "stats")], miss); miss = R.gaps(made_up(few={(2, "DAL"): R.LIVE.MIN_ROWS}), 2026)[2]; ok(f"3. {R.LIVE.MIN_ROWS} rows is enough", miss == [], miss)
d = made_up(half=[(2, "DAL"), (2, "LV")]); miss = R.gaps(d, 2026)[2]; n = sum(r["week"] == "2" and r["team"] == "DAL" for r in csv.DictReader(open(os.path.join(d, "nfl_week_2026.csv")))); ok(f"3. half a game with every player's row ({n} rows, half the points): caught, where a row count alone passes it", miss == [(2, "DAL", "stats"), (2, "LV", "stats")] and n >= R.LIVE.MIN_ROWS, miss)
miss = R.gaps(made_up(one=[("snaps", 1, "NE"), ("roster", 2, "LV")]), 2026)[2]; ok("3. snap counts and a roster down to one row: caught, where one row used to be enough", miss == [(1, "NE", "snap counts"), (2, "LV", "roster")], miss)
miss = R.gaps(made_up(snaps=[(1, "NE")], roster=[(2, "LV")]), 2026)[2]; ok("3. missing snap counts and a missing roster", miss == [(1, "NE", "snap counts"), (2, "LV", "roster")], miss)
n, week, miss, part = R.gaps(made_up(open_games=[(2, "NE")], stats=gone), 2026); ok("4. a week with a game still to play: said so, and that game isn't called missing", (n, week, miss, part) == (3, 2, [], [2]), (n, week, miss, part))
off = [(2, "NE")]; ok("4. a game called off and never scored holds its week", R.gaps(made_up(open_games=off), 2026)[3] == [2]); ok("4. and once the schedule drops it, the week is over", R.gaps(made_up(dropped=off), 2026) == (3, 2, [], []), R.gaps(made_up(dropped=off), 2026))
miss = R.gaps(made_up(code={"LV": "OAK"}), 2026)[2]; ok("5. the schedule's old team code is the same team", miss == [], miss); miss = R.gaps(made_up(post=[(2, "KC")]), 2026)[2]; ok("5. playoff rows don't stand in for a regular-season game", miss == [(2, "KC", "stats")], miss)
D = json.load(open(os.path.join(ROOT, "data", "rookies-beta.json"))); why = R.passed(D["season"], D["through"]); ok(f"6. the page's data (week {D['through']} of {D['season']}) comes from week files that passed", why == "", why); ok("6. another week is refused", bool(R.passed(D["season"], D["through"] + 1)))
t = tempfile.mkdtemp()
for f in [f"{p}_weeks.csv" for p in R.POS] + ["source_check.json"]: shutil.copy(os.path.join(LAB, f), t)
R.HERE, R.STAMP = t, os.path.join(t, "source_check.json"); ok("6. a copy passes too", R.passed(D["season"], D["through"]) == "")
with open(os.path.join(t, "te_weeks.csv"), "a") as h: h.write("2026,95,15,15,H,0,0,0,0,0,0,0,0\n")
ok("6. a changed week file is refused", "aren't the ones" in R.passed(D["season"], D["through"])); os.remove(R.STAMP); ok("6. so is a missing record", "run refresh.py" in R.passed(D["season"], D["through"]))
print(f"## Rookies 2.0 Beta sources: {sum(res)} of {len(res)} passed"); sys.exit(0 if all(res) else 1)
