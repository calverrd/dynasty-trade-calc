"""Self-test of the Rookies 2.0 Beta's schedule check (scripts/backtests/rookies_v2/refresh.py), from Fable's review (Dec 22 2026). Made-up files only, no network, no pandas.
The page was first built with a weekly file from Monday night and a schedule from Tuesday morning, so two teams' rookies counted as not playing. Each case has to be caught, and the first guard (compare with the live rookie file) is run beside it:
  1. everything in: no gap, the right game count and week
  2. a finished game with no stats: both teams named. The first guard says nothing when the live file shares the gap, or is on another week
  3. a game only partly in; a team with no snap counts; a team with no roster: each named
  4. a week with a game still to play: said so
  5. old team codes and playoff rows: no false alarm, no false comfort
  6. the page's own data: its season and week, and the week files it was built from, are the ones the check passed on; a changed file or another week is refused
usage: python3 tests/site/check_rookies_refresh.py [repo root]"""
import csv, json, os, shutil, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."); LAB = os.path.join(ROOT, "scripts", "backtests", "rookies_v2"); sys.path.insert(0, LAB)
import refresh as R  # noqa: E402

res = []
def ok(msg, cond, extra=""): res.append(bool(cond)); print(f"{'ok  ' if cond else 'FAIL'} {msg}{'' if cond or not extra else ' :: ' + str(extra)}")


def made_up(stats=(), snaps=(), roster=(), open_games=(), code=None, few=None, post=()):
    """a season of two weeks and four teams. stats / snaps / roster: (week, team) left out; few: {(week, team): stat rows}; post: (week, team) whose rows are playoff rows"""
    d = tempfile.mkdtemp(); code = code or {}; games = [(1, "KC", "NE"), (1, "LV", "DAL"), (2, "NE", "KC"), (2, "DAL", "LV")]
    def put(f, head, rows):
        with open(os.path.join(d, f), "w", newline="") as h: w = csv.writer(h); w.writerow(head); w.writerows(rows)
    put("games.csv", ["season", "game_type", "week", "home_team", "home_score", "away_team"], [[2026, "REG", w, code.get(a, a), "" if (w, a) in open_games else 20, code.get(b, b)] for w, a, b in games] + [[2026, "WC", 19, "KC", 20, "NE"], [2025, "REG", 1, "SEA", 20, "SF"]])
    tw = [(w, t) for w, a, b in games for t in (a, b)]; put("nfl_week_2026.csv", ["week", "team", "season_type"], [[w, t, "POST" if (w, t) in post else "REG"] for w, t in tw if (w, t) not in stats for _ in range((few or {}).get((w, t), 25))])
    put("snaps_2026.csv", ["week", "team", "game_type"], [[w, t, "REG"] for w, t in tw if (w, t) not in snaps for _ in range(40)]); put("roster_week_2026.csv", ["week", "team", "game_type"], [[w, t, "REG"] for w, t in tw if (w, t) not in roster for _ in range(53)]); return d


first_guard = lambda live_week, live_games, week, games: "not run" if live_week != week else [n for n in games if live_games.get(n, 0) > games[n]]      # make_beta_json.py's first version
n, week, miss, part = R.gaps(made_up(), 2026); ok(f"1. everything in: {n} games through week {week}, nothing missing", (n, week, miss, part) == (4, 2, [], []), (n, week, miss, part))
gone = [(2, "KC"), (2, "NE")]; miss = R.gaps(made_up(stats=gone), 2026)[2]; ok("2. a finished game with no stats: both teams are named", miss == [(2, "KC", "stats"), (2, "NE", "stats")], miss)
ok("2. the first guard says nothing when the live file shares the gap", first_guard(2, {"a rookie": 1}, 2, {"a rookie": 1}) == []); ok("2. and doesn't run when the live file is a week behind", first_guard(1, {"a rookie": 1}, 2, {"a rookie": 1}) == "not run"); ok("2. it did catch a live file that had the game", first_guard(2, {"a rookie": 2}, 2, {"a rookie": 1}) == ["a rookie"])
miss = R.gaps(made_up(few={(2, "DAL"): 8}), 2026)[2]; ok("3. a game only partly in (8 stat rows)", miss == [(2, "DAL", "stats")], miss); miss = R.gaps(made_up(few={(2, "DAL"): R.ROWS}), 2026)[2]; ok(f"3. {R.ROWS} rows is enough", miss == [], miss)
miss = R.gaps(made_up(snaps=[(1, "NE")], roster=[(2, "LV")]), 2026)[2]; ok("3. missing snap counts and a missing roster", miss == [(1, "NE", "snap counts"), (2, "LV", "roster")], miss)
n, week, miss, part = R.gaps(made_up(open_games=[(2, "NE")], stats=gone), 2026); ok("4. a week with a game still to play: said so, and that game isn't called missing", (n, week, miss, part) == (3, 2, [], [2]), (n, week, miss, part))
miss = R.gaps(made_up(code={"LV": "OAK"}), 2026)[2]; ok("5. the schedule's old team code is the same team", miss == [], miss); miss = R.gaps(made_up(post=[(2, "KC")]), 2026)[2]; ok("5. playoff rows don't stand in for a regular-season game", miss == [(2, "KC", "stats")], miss)
D = json.load(open(os.path.join(ROOT, "data", "rookies-beta.json"))); why = R.passed(D["season"], D["through"]); ok(f"6. the page's data (week {D['through']} of {D['season']}) comes from week files that passed", why == "", why); ok("6. another week is refused", bool(R.passed(D["season"], D["through"] + 1)))
t = tempfile.mkdtemp()
for f in [f"{p}_weeks.csv" for p in R.POS] + ["source_check.json"]: shutil.copy(os.path.join(LAB, f), t)
R.HERE, R.STAMP = t, os.path.join(t, "source_check.json"); ok("6. a copy passes too", R.passed(D["season"], D["through"]) == "")
with open(os.path.join(t, "te_weeks.csv"), "a") as h: h.write("2026,95,15,15,H,0,0,0,0,0,0,0,0\n")
ok("6. a changed week file is refused", "aren't the ones" in R.passed(D["season"], D["through"])); os.remove(R.STAMP); ok("6. so is a missing record", "run refresh.py" in R.passed(D["season"], D["through"]))
print(f"## Rookies 2.0 Beta sources: {sum(res)} of {len(res)} passed"); sys.exit(0 if all(res) else 1)
