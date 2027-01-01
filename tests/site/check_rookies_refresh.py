"""Self-test of the Rookies 2.0 Beta's schedule check and its Tuesday run (scripts/backtests/rookies_v2/refresh.py), from Fable's review and the owner's yes to a weekly update (Dec 22 2026). Made-up files only, no network, no pandas.
The page was first built with a weekly file from Monday night and a schedule from Tuesday morning, so two teams' rookies counted as not playing. Each case has to be caught, and the first guard (compare with the live rookie file) is run beside it:
  1. everything in: no gap, the right game count and week
  2. a finished game with no stats: both teams named. The first guard says nothing when the live file shares the gap, or is on another week
  3. a game only partly in: too few stat rows, or enough rows whose points don't reach the final score (Fable's second read: a row count alone lets half a game through); snap counts or a roster missing, or down to a row: each named
  4. a week with a game still to play: said so. A game called off holds its week the same way, until the schedule drops it
  5. old team codes and playoff rows: no false alarm, no false comfort
  6. the page's own data: its season and week, and the week files it was built from, are the ones the check passed on; a changed file or another week is refused
  7. the Tuesday run's two looks at what changed, on copies of the real files with one thing altered: a normal week and a few stat corrections pass; games already counted that moved, a past class, a grade, a lost rookie, a week going back don't
  7b. the first run of a new season: a class nobody has seen comes in and last season's is a past one; what only that week may change passes, anything else doesn't
  8. the Tuesday run itself, its builders replaced by stand-ins: a gap (a yellow note, or red on the week's last slot), nothing new, a step that fails, data that looks wrong, a good week. Whatever goes wrong, every file is what it was
  9. its job in stats-refresh.yml: before the live one, which waits for it, on main as it is by then, committing the files the run writes and no others; the live job never touches them
usage: python3 tests/site/check_rookies_refresh.py [repo root]"""
import contextlib, copy, csv, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."); LAB = os.path.join(ROOT, "scripts", "backtests", "rookies_v2"); sys.path.insert(0, LAB)
import refresh as R  # noqa: E402
PTS = ["rushing_tds", "receiving_tds", "special_teams_tds", "def_tds", "fumble_recovery_tds", "fg_made", "pat_made", "rushing_2pt_conversions", "receiving_2pt_conversions", "def_safeties"]; FULL = {"receiving_tds": 2, "pat_made": 2, "fg_made": 2}      # 20 points, every team's score here

res = []
def ok(msg, cond, extra=""): res.append(bool(cond)); print(f"{'ok  ' if cond else 'FAIL'} {msg}{'' if cond or not extra else ' :: ' + str(extra)}")


def made_up(stats=(), snaps=(), roster=(), hurt=(), open_games=(), code=None, few=None, post=(), half=(), one=(), dropped=()):
    """a season of two weeks and four teams, every score 20-20. stats / snaps / roster / hurt (the injury reports): (week, team) left out; few: {(week, team): stat rows}; post: (week, team) whose rows are playoff rows; half: (week, team) with every row but half the points;
    one: (file, week, team) down to one row; dropped: (week, home team) of a game the schedule no longer has"""
    d = tempfile.mkdtemp(); code = code or {}; games = [(1, "KC", "NE"), (1, "LV", "DAL"), (2, "NE", "KC"), (2, "DAL", "LV")]
    def put(f, head, rows):
        with open(os.path.join(d, f), "w", newline="") as h: w = csv.writer(h); w.writerow(head); w.writerows(rows)
    left = [(w, a, b) for w, a, b in games if (w, a) not in dropped]; score = lambda w, a: "" if (w, a) in open_games else 20
    put("games.csv", ["season", "game_type", "week", "home_team", "home_score", "away_team", "away_score"], [[2026, "REG", w, code.get(a, a), score(w, a), code.get(b, b), score(w, a)] for w, a, b in left] + [[2026, "WC", 19, "KC", 20, "NE", 20], [2025, "REG", 1, "SEA", 20, "SF", 20]])
    off = {(w, t) for w, a, b in games if (w, a) in open_games or (w, a) in dropped for t in (a, b)}; tw = [(w, t) for w, a, b in games for t in (a, b) if (w, t) not in off]; line = lambda w, t, i: [(FULL.get(c, 0) // (2 if (w, t) in half else 1)) if i == 0 else "" for c in PTS]
    put("nfl_week_2026.csv", ["week", "team", "season_type"] + PTS, [[w, t, "POST" if (w, t) in post else "REG"] + line(w, t, i) for w, t in tw if (w, t) not in stats for i in range((few or {}).get((w, t), 25))])
    put("snaps_2026.csv", ["week", "team", "game_type"], [[w, t, "REG"] for w, t in tw if (w, t) not in snaps for _ in range(1 if ("snaps", w, t) in one else 40)]); put("roster_week_2026.csv", ["week", "team", "game_type"], [[w, t, "REG"] for w, t in tw if (w, t) not in roster for _ in range(1 if ("roster", w, t) in one else 53)]); put("injuries_2026.csv", ["week", "team", "game_type"], [[w, t, "REG"] for w, t in tw if (w, t) not in hurt for _ in range(9)]); return d


first_guard = lambda live_week, live_games, week, games: "not run" if live_week != week else [n for n in games if live_games.get(n, 0) > games[n]]      # make_beta_json.py's first version
n, week, miss, part = R.gaps(made_up(), 2026); ok(f"1. everything in: {n} games through week {week}, nothing missing", (n, week, miss, part) == (4, 2, [], []), (n, week, miss, part))
gone = [(2, "KC"), (2, "NE")]; miss = R.gaps(made_up(stats=gone), 2026)[2]; ok("2. a finished game with no stats: both teams are named", miss == [(2, "KC", "stats"), (2, "NE", "stats")], miss)
ok("2. the first guard says nothing when the live file shares the gap", first_guard(2, {"a rookie": 1}, 2, {"a rookie": 1}) == []); ok("2. and doesn't run when the live file is a week behind", first_guard(1, {"a rookie": 1}, 2, {"a rookie": 1}) == "not run"); ok("2. it did catch a live file that had the game", first_guard(2, {"a rookie": 2}, 2, {"a rookie": 1}) == ["a rookie"])
miss = R.gaps(made_up(few={(2, "DAL"): 8}), 2026)[2]; ok("3. a game only partly in (8 stat rows)", miss == [(2, "DAL", "stats")], miss); miss = R.gaps(made_up(few={(2, "DAL"): R.LIVE.MIN_ROWS}), 2026)[2]; ok(f"3. {R.LIVE.MIN_ROWS} rows is enough", miss == [], miss)
d = made_up(half=[(2, "DAL"), (2, "LV")]); miss = R.gaps(d, 2026)[2]; n = sum(r["week"] == "2" and r["team"] == "DAL" for r in csv.DictReader(open(os.path.join(d, "nfl_week_2026.csv")))); ok(f"3. half a game with every player's row ({n} rows, half the points): caught, where a row count alone passes it", miss == [(2, "DAL", "stats"), (2, "LV", "stats")] and n >= R.LIVE.MIN_ROWS, miss)
miss = R.gaps(made_up(one=[("snaps", 1, "NE"), ("roster", 2, "LV")]), 2026)[2]; ok("3. snap counts and a roster down to one row: caught, where one row used to be enough", miss == [(1, "NE", "snap counts"), (2, "LV", "roster")], miss)
miss = R.gaps(made_up(snaps=[(1, "NE")], roster=[(2, "LV")]), 2026)[2]; ok("3. missing snap counts and a missing roster", miss == [(1, "NE", "snap counts"), (2, "LV", "roster")], miss)
miss = R.gaps(made_up(hurt=[(2, "LV")]), 2026)[2]; ok("3. one team with nobody on the injury report: it happens, no gap", miss == [], miss); miss = R.gaps(made_up(hurt=[(2, t) for t in ("DAL", "KC", "LV", "NE")]), 2026)[2]; ok(f"3. nobody's injury report for a week ({R.REPORTS}+ teams): caught, or a hurt rookie would count as not used", miss == [(2, t, "injury reports") for t in ("DAL", "KC", "LV", "NE")], miss)
n, week, miss, part = R.gaps(made_up(open_games=[(2, "NE")], stats=gone), 2026); ok("4. a week with a game still to play: said so, and that game isn't called missing", (n, week, miss, part) == (3, 2, [], [2]), (n, week, miss, part))
off = [(2, "NE")]; ok("4. a game called off and never scored holds its week", R.gaps(made_up(open_games=off), 2026)[3] == [2]); ok("4. and once the schedule drops it, the week is over", R.gaps(made_up(dropped=off), 2026) == (3, 2, [], []), R.gaps(made_up(dropped=off), 2026))
miss = R.gaps(made_up(code={"LV": "OAK"}), 2026)[2]; ok("5. the schedule's old team code is the same team", miss == [], miss); miss = R.gaps(made_up(post=[(2, "KC")]), 2026)[2]; ok("5. playoff rows don't stand in for a regular-season game", miss == [(2, "KC", "stats")], miss)
D = json.load(open(os.path.join(ROOT, "data", "rookies-beta.json"))); why = R.passed(D["season"], D["through"]); ok(f"6. the page's data (week {D['through']} of {D['season']}) comes from week files that passed", why == "", why); ok("6. another week is refused", bool(R.passed(D["season"], D["through"] + 1)))
t = tempfile.mkdtemp()
for f in [f"{p}_weeks.csv" for p in R.POS] + ["source_check.json"]: shutil.copy(os.path.join(LAB, f), t)
R.HERE, R.STAMP = t, os.path.join(t, "source_check.json"); ok("6. a copy passes too", R.passed(D["season"], D["through"]) == "")
with open(os.path.join(t, "te_weeks.csv"), "a") as h: h.write("2026,95,15,15,H,0,0,0,0,0,0,0,0\n")
ok("6. a changed week file is refused", "aren't the ones" in R.passed(D["season"], D["through"])); os.remove(R.STAMP); ok("6. so is a missing record", "run refresh.py" in R.passed(D["season"], D["through"]))

# ---------------------------------------------------------------- 6b. a man whose teams have played 16 games in 16 weeks (Dec 29 2026: Justin Joly changed teams and missed his bye, and the Tuesday run stopped)
ok("6b. before the season is over his odds stop at game 15 (QB 16), however many games his teams have played", [R.shown(k, one) for k, one in ((3, False), (15, False), (16, False), (17, False), ("16", False), (15, True), (16, True), (17, True))] == [3, 15, 15, 15, 15, 15, 16, 16])
bad = [r[0] for p, v in D["pos"].items() if not v["over"] for r in v["rows"] if r[1] == D["season"] and (len(r[v["fields"].index("v")]) != R.shown(r[v["fields"].index("k")], p == "QB") or None in r[v["fields"].index("v")])]; ok("6b. on the page: a number after every game that counts, none missing", not bad, bad[:5])

def one_game_more(broken=False, order=("wr", "rb", "te")):
    """the real builder on a copy of the site, with one more team game for a rookie whose odds after game 15 are in (this season's, not a QB; the first position in order that has one); None when there's nobody (a season just started or over). broken: the builder as it was before Dec 29"""
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(os.path.join(ROOT, "scripts", "backtests"), os.path.join(d, "scripts", "backtests"), ignore=lambda at, names: [n for n in names if n.startswith("locked") or (at.endswith("backtests") and n not in ("rookies_v2", "prospects_v3", "refresh"))]); [os.symlink(os.path.join(ROOT, "scripts", n), os.path.join(d, "scripts", n)) for n in os.listdir(os.path.join(ROOT, "scripts")) if n != "backtests"]; os.makedirs(os.path.join(d, "data")); shutil.copy(os.path.join(ROOT, "data", "rookie-y2.json"), os.path.join(d, "data")); shutil.copy(os.path.join(ROOT, "model-facts.js"), d)
        lab = os.path.join(d, "scripts", "backtests", "rookies_v2"); who = None
        for p in order:
            f = os.path.join(lab, f"{p}_current.csv"); T = list(csv.DictReader(open(f, encoding="utf-8"))); r = next((r for r in T if r["yr"] == str(D["season"]) and r["y1"] == "" and r.get("y24_g15")), None)
            if r and not who:
                r["team_games"] = "16"; who = (p.upper(), r["name"])
                with open(f, "w", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, T[0]); w.writeheader(); w.writerows(T)
        if not who: return None
        if broken: f = os.path.join(lab, "make_beta_json.py"); b = open(f, encoding="utf-8").read(); open(f, "w", encoding="utf-8").write(b.replace('refresh.shown(r["team_games"], one)', 'int(r["team_games"])').replace("refresh.shown(r.team_games, one)", "int(r.team_games)"))
        q = subprocess.run([sys.executable, os.path.join(lab, "make_beta_json.py")], capture_output=True, text=True); f = os.path.join(d, "data", "rookies-beta.json"); row = None
        if q.returncode == 0: v = json.load(open(f, encoding="utf-8"))["pos"][who[0]]; row = next(dict(zip(v["fields"], r)) for r in v["rows"] if r[0] == who[1] and r[1] == D["season"])
        return q.returncode, who, row, q.stderr[-300:]
lib = all(importlib.util.find_spec(m) for m in ("pandas", "sklearn")); a, b, te = (one_game_more(), one_game_more(True), one_game_more(order=("te",))) if lib else (None, None, None)
if not lib: print("     6b. (pandas or scikit-learn isn't installed: the builder isn't run here)")
elif a is None: print("     6b. (nobody this season has odds after game 15 yet, or the season is over: the builder isn't run on a 16-game rookie today)")
else: ok("6b. the builder itself, on a rookie with 16 team games before the season is over: it finishes, says 16 games and shows 15 numbers", a[0] == 0 and a[2]["k"] == 16 and len(a[2]["v"]) == 15 and None not in a[2]["v"], a); ok("6b. (as it was before the fix, it stops there)", b[0] != 0 and "TypeError" in b[3], b)
if te: ok("6b. a tight end whose teams have played 16 games before the season is over keeps his draft-day odds: his page numbers don't start moving until game 16 is counted", te[0] == 0 and te[2]["k"] == 16 and te[2]["h"] == te[2]["dd"], te)

# ---------------------------------------------------------------- 7. what changed
NOW, W = D["season"], D["through"]; text = open(os.path.join(LAB, "wr_weeks.csv"), encoding="utf-8").read(); H, *body = text.splitlines(); at = {c: i for i, c in enumerate(H.split(","))}; mine = [i for i, l in enumerate(body) if l.split(",")[at["yr"]] == str(NOW)]
def week_file(n, col="pts", drop=False):
    """the receivers' week file with n of this season's games altered, or gone"""
    b = list(body)
    for i in mine[:: max(1, len(mine) // n)][:n] if n else []: c = b[i].split(","); c[at[col]] = "9.9"; b[i] = None if drop else ",".join(c)
    return "\n".join([H] + [l for l in b if l is not None]) + "\n"
few, many = int(R.EARLIER * len(mine) * .6), int(R.EARLIER * len(mine) * 1.5); more = text + "".join(",".join([str(NOW), "4", "99", str(W + 1), "P"] + ["1"] * (len(at) - 5)) + "\n" for _ in range(1))
ok(f"7. games already counted: the same, a new week's rows, or {few} of {len(mine)} corrected: fine", R.earlier(text, text, NOW) == [] and R.earlier(text, more, NOW) == [] and R.earlier(text, week_file(few), NOW) == [])
ok(f"7. {many} changed, or {many} gone: stopped", len(R.earlier(text, week_file(many), NOW)) == 1 and len(R.earlier(text, week_file(many, "snap"), NOW)) == 1 and len(R.earlier(text, week_file(many, drop=True), NOW)) == 1, R.earlier(text, week_file(many), NOW))
old = "\n".join([H] + [l for i, l in enumerate(body) if i not in set(mine)]) + "\n"; ok("7. a past class's rows aren't this check's business (season.py never writes them)", R.earlier(text, old.replace(",P,", ",S,") + "".join(body[i] + "\n" for i in mine), NOW) == [])
def page(f=None, week=1):
    """the page's data a week later: every rookie's team has played once more, without him. f alters it"""
    d = copy.deepcopy(D); d["through"] += week
    for p, v in d["pos"].items():
        i = {c: j for j, c in enumerate(v["fields"])}
        for r in v["rows"]:
            if r[i["yr"]] == NOW: r[i["k"]] += week; r[i["be"]] += week
    if f: f(d)
    return d
def rook(p="WR", yr=NOW, n=0): return lambda d: (lambda v: ([r for r in v["rows"] if r[v["fields"].index("yr")] == yr][n], {c: j for j, c in enumerate(v["fields"])}))(d["pos"][p])
def alter(c, x, **k):
    def f(d): r, i = rook(**k)(d); r[i[c]] = x(r[i[c]]) if callable(x) else x
    return f
def lose(d): v = d["pos"]["TE"]; i = v["fields"].index("yr"); v["rows"].remove(next(r for r in v["rows"] if r[i] == NOW))
def fewer(d): r, i = rook()(d); r[i["g"]] -= 2; r[i["be"]] += 2
def season_end(d):
    for p in ("WR", "RB", "TE"): d["pos"][p]["over"] = True
same = R.odd(D, page(week=0)); ok("7. the page's data: nothing new, a normal week, two weeks at once, and the season's end: fine", same == [] and R.odd(D, page()) == [] and R.odd(D, page(week=2)) == [] and R.odd(D, page(season_end)) == [], (same, R.odd(D, page())))
for name, f in {"a past rookie's odds moved": alter("h", 12.3, yr=2019), "last season's class moved": alter("g", 1, yr=NOW - 1), "a grade changed": lambda d: d["pos"]["WR"]["grade"].update(hits=40), "the shown model changed": lambda d: d["pos"]["TE"].update(shows="live"), "the past half of the tier table changed": lambda d: d["pos"]["RB"]["matrix"][0]["hit"].__setitem__(0, 1), "last season's count in it changed": lambda d: d["pos"]["RB"]["matrix"][0]["now"].update({str(NOW - 1): 99}),
                "how the 90%+ rookies did changed": lambda d: d["high"].update(hit=3), "a rookie is gone": lose, "a rookie lost two games": fewer, "his games don't add up": alter("be", lambda x: x + 1), "a team played twice in a week": alter("k", lambda x: x + 1), "odds over 100": alter("s", 101.0), "the marks are out of order": alter("t", 99.0), "a rookie has no odds": alter("h", None), "odds of 100 over Years 2-4": alter("s", 100), "his draft-day odds moved": alter("dd", lambda x: x + 1), "a projection that can't be one": alter("p", 99.0), "his place in his class is past its size": alter("rk", 99), "the table of what the odds said changed": lambda d: d["bands"][4].update(did=.8), "when they start changed": lambda d: d["pos"]["QB"].update(start=1), "a career number under his odds": alter("c", 0.0), "the week went back": lambda d: d.update(through=W - 1)}.items():
    why = R.odd(D, page(f)); ok(f"7. {name}: stopped ({why[0] if why else 'nothing said'})", bool(why))
now_only = page(); now_only["pos"]["RB"]["matrix"][0]["now"][str(NOW)] += 1; ok("7. this season's count in the tier table may change", R.odd(D, now_only) == [])

# ---------------------------------------------------------------- 7b. the first run of a new season (Dec 31 2026): seasons.NOW has moved on, last season's class is finished, a class nobody has seen comes in
def turn(f=None, over=True):
    """(the page as January leaves it, the page after Week 1 of the next season). f alters the second"""
    a = copy.deepcopy(D)
    for v in a["pos"].values(): v["over"] = over
    b = copy.deepcopy(a); b.update(season=NOW + 1, through=1)
    for p, v in b["pos"].items():
        i = {c: j for j, c in enumerate(v["fields"])}; mine = [r for r in v["rows"] if r[i["yr"]] == NOW]; new = [list(r) for r in mine[:3]]; v["over"] = False
        for r in mine: r[i["k"]] = None; r[i["v"]] = [int(x) for x in r[i["v"]]]
        for n, r in enumerate(new):
            for c, x in dict(n=f"Rookie {n}", yr=NOW + 1, k=1, g=1, os=0, hu=0, be=0, rk=n + 1, of=3, v=[r[i["dd"]]]).items(): r[i[c]] = x
        v["rows"] = new + v["rows"]
        for m in v["matrix"]: m["now"] = {str(NOW + 1): sum(r[i["tier"]] == m["tier"] for r in new), str(NOW): sum(r[i["tier"]] == m["tier"] for r in mine)}
    if f: f(b)
    return a, b
why = R.odd(*turn()); ok("7b. a new season's first week: fine", why == [], why)
def two_on(d): d["season"] += 1
def nobody(d): v = d["pos"]["TE"]; i = v["fields"].index("yr"); v["rows"] = [r for r in v["rows"] if r[i] != NOW + 1]
for name, pair in {"last season's rookie year isn't finished on the page": turn(over=False), "a past rookie's odds moved": turn(alter("h", 12.3, yr=2019)), "last season's rookie changed": turn(alter("g", 1)), "a grade changed": turn(lambda d: d["pos"]["WR"]["grade"].update(hits=40)), "the past half of the tier table changed": turn(lambda d: d["pos"]["RB"]["matrix"][0]["hit"].__setitem__(0, 1)),
                   "the tier table counts the new class wrong": turn(lambda d: d["pos"]["RB"]["matrix"][0]["now"].update({str(NOW + 1): 9})), "a position has no new class": turn(nobody), "a new rookie with no odds": turn(alter("h", None, yr=NOW + 1)), "his games don't add up": turn(alter("be", 1, yr=NOW + 1)), "it starts at Week 0": turn(lambda d: d.update(through=0)),
                   "two seasons at once": turn(two_on)}.items(): why = R.odd(*pair); ok(f"7b. {name}: stopped ({why[0] if why else 'nothing said'})", bool(why))
d = made_up(open_games=[(1, "KC"), (1, "LV"), (2, "NE"), (2, "DAL")]); ok("7b. the next season has begun: from its first finished game on, not before, and a playoff game isn't one", R.begun(made_up(), 2026) and not R.begun(d, 2026) and not R.begun(made_up(), 2027))
def monday(season):
    """main() --weekly with last season's date still in seasons.py"""
    argv, sys.argv, keep, said = sys.argv, ["refresh.py", made_up(), "--weekly"], (R.fetch, R.weekly, R.constants), io.StringIO(); ran = []; R.fetch, R.weekly, R.constants = (lambda *a: None), (lambda *a: ran.append(a)), (lambda: dict(NOW=season, REL="", FIRST=1999))
    try:
        with contextlib.redirect_stdout(said): R.main()
        return 0, said.getvalue(), ran
    except SystemExit as e: return e.code, said.getvalue(), ran
    finally: sys.argv = argv; R.fetch, R.weekly, R.constants = keep
c, said, ran = monday(2025); ok("7b. the date in seasons.py is a season old: red, it says what to change, and nothing is built", c == 1 and "Set NOW = 2026" in said and not ran, (c, said)); c, said, ran = monday(2026); ok("7b. the date is right: on to the run", c == 0 and len(ran) == 1, (c, said))

# ---------------------------------------------------------------- 8. the Tuesday run
FILES = [f"{p}_{k}.csv" for k in ("weeks", "rookies", "current") for p in R.POS] + ["source_check.json"]
def tuesday(builders, last=False, week=W + 1, **k):
    """weekly() in a copy of the lab: (exit code, what it said, the steps it ran, is every file as it was, its page's week)"""
    t = tempfile.mkdtemp(); ran = []
    for f in FILES + ["build.py"]: shutil.copy(os.path.join(LAB, f), t)
    R.HERE, R.STAMP, R.PAGE = t, os.path.join(t, "source_check.json"), os.path.join(t, "page.json"); shutil.copy(os.path.join(ROOT, "data", "rookies-beta.json"), R.PAGE); look = lambda: {f: open(os.path.join(t, f), "rb").read() for f in FILES + ["page.json"]}; was = look()
    def run(name, *a):
        ran.append(name)
        if name in builders: builders[name](t)
    R.run, R.gaps, said = run, lambda raw, y: GAPS(made_up(**k), y) if k else (240, week, [], []), io.StringIO(); code = 0
    with contextlib.redirect_stdout(said):
        try: R.weekly("raw", NOW, last)
        except SystemExit as e: code = e.code
    R.gaps = GAPS; return code, said.getvalue(), ran, look() == was, json.load(open(R.PAGE))["through"]
GAPS = R.gaps
def fail(t): raise R.subprocess.CalledProcessError(1, ["python", "current.py"])
def new_week(t):
    for p in R.POS: open(os.path.join(t, f"{p}_weeks.csv"), "a").write(f"{NOW},1,99,{W + 1},P" + ",1" * (len(at) - 5) + "\n")
write = lambda f=None: lambda t: json.dump(page(f), open(os.path.join(t, "page.json"), "w")); good = {"season.py": new_week, "make_beta_json.py": write()}
c, said, ran, kept, w = tuesday(good, stats=gone); ok("8. a finished game with no stats, a Tuesday slot: a yellow note that names it, nothing run, nothing changed, green", c == 0 and said.startswith("::warning::") and "week 2 KC, week 2 NE" in said and f"still through Week {W}" in said and not ran and kept, (c, said, ran))
c, said, ran, kept, w = tuesday(good, last=True, stats=gone); ok("8. the same on the week's last slot: red", c == 1 and said.startswith("::error::") and not ran and kept, (c, said))
c, said, ran, kept, w = tuesday(good, open_games=[(2, "NE")]); ok("8. a week with a game still to play: a yellow note, nothing run", c == 0 and "week 2 isn't over" in said and not ran and kept, (c, said))
c, said, ran, kept, w = tuesday({}, week=W); ok("8. nothing new since the last run: it stops before the fits, green", c == 0 and ran == ["season.py"] and "nothing new" in said and kept, (c, said, ran))
c, said, ran, kept, w = tuesday(good); ok(f"8. a good week: season.py, current.py, make_beta_json.py, and the page moves to Week {W + 1}", c == 0 and ran == ["season.py", "current.py", "make_beta_json.py"] and w == W + 1 and not kept, (c, said, ran, w))
for name, b in {"the fits stop with an error": {**good, "current.py": fail}, "season.py stops with an error": {"season.py": fail}, "the games already counted have moved": {**good, "season.py": lambda t: open(os.path.join(t, "wr_weeks.csv"), "w", encoding="utf-8").write(week_file(many))}, "the page's data looks wrong": {**good, "make_beta_json.py": write(lose)}}.items():
    c, said, ran, kept, w = tuesday(b); ok(f"8. {name}: red, and every file is back as it was ({said.strip().splitlines()[-1][9:120]})", c == 1 and said.strip().splitlines()[-1].startswith("::error::") and kept and w == W, (c, said, kept))

# ---------------------------------------------------------------- 9. its job in the workflow
flow = open(os.path.join(ROOT, ".github", "workflows", "stats-refresh.yml"), encoding="utf-8").read(); jobs = dict(re.findall(r"^  (\w+):\n((?:(?:    .*|\s*|  #.*)\n)+)", flow[flow.index("\njobs:"):] + "\n", re.M)); beta, live = jobs.get("beta", ""), jobs.get("stats", ""); code = lambda t: "\n".join(l for l in t.splitlines() if not l.strip().startswith("#"))
GO = r"^    if: \$\{\{ !cancelled\(\) && needs\.slot\.outputs\.go != 'false' \}\}$"
ok("9. two jobs: Rookies 2.0, then the live refresh once it is over, whichever way it ended", list(jobs) == ["slot", "beta", "stats"] and re.search(r"^    needs: slot$", beta, re.M) and re.search(GO, beta, re.M) and re.search(r"^    needs: \[slot, beta\]$", live, re.M) and re.search(GO, live, re.M) and "timeout-minutes" in beta, list(jobs))
ok("9. it starts from main as it is by then", re.search(r"uses: actions/checkout@v\d+\n        with:\n          ref: main\n", beta)); ok("9. the live job starts from the branch as the first job left it", re.search(r"uses: actions/checkout@v\d+\n        with:\n          ref: \$\{\{ github\.ref_name \}\}\n", live)); ok("9. the live job never touches the beta's files or scripts", not re.search(r"rookies-beta|rookies_v2", code(live)))
cmd = re.search(r"run: (python scripts/backtests/rookies_v2/refresh\.py .*)", beta); slots = re.findall(r'^    - cron: "(.+)"', flow, re.M); ok("9. it runs refresh.py --weekly, with --last-slot on Wednesday's slot alone", bool(cmd) and " --weekly " in cmd[1] and f"(github.event.schedule || inputs.slot) == '{slots[-1]}' && '--last-slot'" in cmd[1] and slots[-1].endswith(" 3"), cmd and cmd[1])
add = re.search(r"git add (.*)", beta)[1].split(); names = [x for a in add for x in (lambda m: [f"{m[1]}{p}_{k}.csv" for k in m[3].split(",") for p in m[2].split(",")] if m else [a])(re.match(r"(.*/)\{(.+?)\}_\{(.+?)\}\.csv$", a))]; want = {"data/rookies-beta.json"} | {f"scripts/backtests/rookies_v2/{f}" for f in FILES}
ok(f"9. it commits the {len(want)} files the run writes and no others", set(names) == want and all(os.path.exists(os.path.join(ROOT, f)) for f in names), (sorted(set(names) ^ want)))
pins = dict(re.findall(r"(numpy|pandas|scikit-learn)==([\d.]+)", beta)); ok(f"9. with the libraries pinned: {pins}", len(pins) == 3)
print(f"## Rookies 2.0 Beta sources and weekly run: {sum(res)} of {len(res)} passed"); sys.exit(0 if all(res) else 1)
