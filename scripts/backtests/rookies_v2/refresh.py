"""Bring the Rookies 2.0 Beta tab up to date, and the checks that have to pass first.

    python3 refresh.py RAW_DIR --weekly [--last-slot]    # what the Tuesday refresh runs (stats-refresh.yml, job beta): this season's class alone
    python3 refresh.py RAW_DIR            # by hand, every class: this season's files fresh, the check, then build.py, current.py and make_beta_json.py
    python3 refresh.py RAW_DIR --check    # the schedule check alone, on the files as they are
    python3 refresh.py RAW_DIR --all      # the schedule check on every season the models use

The schedule check (Dec 22 2026, from Fable's review): every finished regular-season game has its stats, snap counts, a roster and injury reports for both teams, and the last week played is over. The first build mixed a weekly file from Monday
night with a schedule from Tuesday morning, so New England's and Kansas City's rookies counted as not playing. Comparing with the live rookie file can't see that when the two files are on different weeks or share the gap. The schedule can.
Stats and snap counts are checked by the live Tuesday refresh's own rule (scripts/refresh/check_games.py, N175): enough rows, and stats whose points add up to the final score, so half a game can't pass. The roster needs ROSTER rows a team,
and a week with no injury reports for REPORTS or more of the teams that played doesn't have them yet.
A game that never gets a final score, called off say, leaves its week unfinished, and nothing is built from then on until the schedule drops the game (it dropped the only one so far, Buffalo at Cincinnati in 2022).
It leaves source_check.json: the season, the week, the games, and the hashes of the week files built from them. make_beta_json.py won't write the page's data without a match.

--weekly (Dec 22 2026, owner): downloads this season's files, runs the check, builds this season's rows (season.py), scores them (current.py --season) and writes the page's data. The other classes and the fits' own rows don't move.
  A gap in the files: nothing changes, a yellow note, and the next slot tries again. With --last-slot (Wednesday's, the week's last) it ends red.
  Nothing new: it stops before the fits.
  Before the new data counts, two looks at what changed: the games already counted are still what they were (earlier), and the page's data differs only where it should (odd). If either fails, last week's files go back and it ends red.
Everything but the building itself needs only the standard library, so the site checks can run it.
"""
import ast, collections, csv, hashlib, io, json, os, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, "..", "..", "refresh")); import check_games as LIVE
sys.path.append(os.path.join(HERE, "..", "..", "predraft")); import seasons as DATES
STAMP = os.path.join(HERE, "source_check.json"); PAGE = os.path.join(HERE, "..", "..", "..", "data", "rookies-beta.json"); POS = ["wr", "rb", "te", "qb"]
# NUMBERS.md N174
ROSTER = 40      # roster rows for a team in a finished game; the fewest in any since 2002 is 51
REPORTS = 3      # teams with no injury-report row in a finished week before the week counts as not in; since 2009 never more than one
EARLIER = .05    # the share of this season's games already counted that may change from one run to the next (stat corrections)
SOURCES = [("stats", "nfl_week_{}.csv", 1999, "stats_player/stats_player_week_{}.csv"), ("snap counts", "snaps_{}.csv", 2013, "snap_counts/snap_counts_{}.csv"), ("roster", "roster_week_{}.csv", 2002, "weekly_rosters/roster_weekly_{}.csv"),
           ("injury reports", "injuries_{}.csv", 2009, "injuries/injuries_{}.csv")]
EVERY = [("games.csv", "schedules/games.csv"), ("players.csv", "players/players.csv"), ("draft_picks.csv", "draft_picks/draft_picks.csv")]      # one file for all seasons


def constants():
    """build.py's own team codes, address and first season, read without importing it (it needs pandas), and the season under way"""
    out = dict(NOW=DATES.NOW)
    for n in ast.parse(open(os.path.join(HERE, "build.py"), encoding="utf-8").read()).body:
        if isinstance(n, ast.Assign):
            try: v = ast.literal_eval(n.value)
            except ValueError: continue
            t = n.targets[0]; out.update(zip([x.id for x in t.elts], v) if isinstance(t, ast.Tuple) else [(t.id, v)])
    return out


def gaps(raw, season):
    """(finished games, last week with one, [(week, team, what is missing)], [weeks with some games still to play])"""
    team = constants()["TEAM"]; code = lambda t: team.get(t, t); rows = lambda f: csv.DictReader(open(os.path.join(raw, f), newline="", encoding="utf-8")); final = lambda r: r["home_score"] not in ("", "NA")
    G = [r for r in rows("games.csv") if r["season"] == str(season) and r["game_type"] == "REG"]; want = {(int(r["week"]), code(r[k])) for r in G if final(r) for k in ("home_team", "away_team")}; weeks = collections.defaultdict(set); miss = []
    for r in G: weeks[int(r["week"])].add(final(r))
    at = lambda f: os.path.join(raw, f.format(season)); short = {"stats": LIVE.no_stats, "snap counts": LIVE.no_snaps}
    for name, f, since, _ in SOURCES:
        if season < since: continue
        if name in short: miss += sorted((int(g["week"]), t, name) for g, lack in short[name](at("games.csv"), at(f), season) for t in lack); continue
        have = collections.Counter((int(float(r["week"])), code(r["team"])) for r in rows(f.format(season)) if r["game_type"] == "REG"); lack = [(w, t, name) for w, t in sorted(want) if have[(w, t)] < (ROSTER if name == "roster" else 1)]
        n = collections.Counter(w for w, _, _ in lack); miss += [x for x in lack if name == "roster" or n[x[0]] >= REPORTS]
    return len(want) // 2, max((w for w, _ in want), default=0), miss, sorted(w for w, v in weeks.items() if v == {True, False})


def begun(raw, season):
    """is a regular-season game of that season over? seasons.NOW is moved by hand; without this the Tuesday run would find nothing new, all season, and say so in green (Dec 31 2026)"""
    return any(r["season"] == str(season) and r["game_type"] == "REG" and r["home_score"] not in ("", "NA") for r in csv.DictReader(open(os.path.join(raw, "games.csv"), newline="", encoding="utf-8")))


def lacking(miss, part):
    """the gaps in words"""
    return "; ".join([f"finished games with no {k}: " + ", ".join(f"week {w} {t}" for w, t, m in miss if m == k) for k in dict.fromkeys(m for _, _, m in miss)] + [f"week {w} isn't over" for w in part])


def shown(games, one):
    """before his rookie season is over: the last game his odds are worked out after, his team's games so far but one short of the season's end, as current.py stops too. A man who changed teams can miss his bye and have
    16 games after Week 16 (Justin Joly, 2026). The season isn't over then, so there is no game-16 number, and odds that wait for the end (TE) go on waiting"""
    return min(int(games), 16 if one else 15)


def hashes(): return {p: hashlib.sha256(open(os.path.join(HERE, f"{p}_weeks.csv"), "rb").read()).hexdigest() for p in POS}


def passed(season, week):
    """why the page's data can't be written, or nothing: called by make_beta_json.py"""
    if not os.path.exists(STAMP): return "no source_check.json: run refresh.py"
    s = json.load(open(STAMP)); return "" if (s["season"], s["week"]) == (season, week) and s["weeks"] == hashes() else "the week files aren't the ones the schedule check passed on: run refresh.py"


def earlier(old, new, season):
    """what is wrong with the games already counted, from one position's week file as it was and as it is now (text): [] when they are what they were, bar a few corrections"""
    look = lambda t: {(r["pick"], int(r["week"])): r for r in csv.DictReader(io.StringIO(t)) if r["yr"] == str(season)}; a, b = look(old), look(new); gone = [k for k in a if k not in b]; moved = [k for k in a if k in b and {**a[k], "k": 0} != {**b[k], "k": 0}]
    return [f"{len(gone)} gone and {len(moved)} changed of the {len(a)} team games already counted (at most {EARLIER:.0%})"] if len(gone) + len(moved) > EARLIER * len(a) else []


def odd(old, new):
    """what looks wrong in the page's new data next to the data it replaces: [] when nothing does. Only this season's rows, their counts by tier, the week and the season's end may differ"""
    if new["season"] != old["season"]: return turned(old, new) if new["season"] == old["season"] + 1 else [f"it goes from the season of {old['season']} to {new['season']}"]
    bad, now, weeks = [], old["season"], new["through"] - old["through"]; bad += [f"{k} changed" for k in sorted(set(old) | set(new)) if k not in ("through", "pos") and old.get(k) != new.get(k)]
    if not 0 <= weeks <= 18: bad.append(f"it goes from Week {old['through']} to Week {new['through']}")
    if set(old["pos"]) != set(new["pos"]): return bad + ["the positions changed"]
    for p, a in old["pos"].items():
        b = new["pos"][p]; bad += [f"{p}: {k} changed" for k in sorted(set(a) | set(b)) if k not in ("rows", "matrix", "over") and a.get(k) != b.get(k)]; still = lambda v: [{**m, "now": {y: n for y, n in m["now"].items() if y != str(now)}} for m in v["matrix"]]
        if a["fields"] != b["fields"]: continue
        A, B = ([dict(zip(v["fields"], r)) for r in v["rows"]] for v in (a, b)); past = lambda L: [r for r in L if r["yr"] != now]; x, y = ({r["pk"]: r for r in L if r["yr"] == now} for L in (A, B))
        if still(a) != still(b) or past(A) != past(B): bad.append(f"{p}: a class before {now} changed")
        if set(x) != set(y): bad.append(f"{p}: the {now} class isn't the same picks"); continue
        for k, r in y.items():
            q = x[k]; ok = 0 <= r["k"] - q["k"] <= weeks and r["g"] >= q["g"] - 1 and r["g"] + r["os"] + r["hu"] + r["be"] == r["k"]; o = [r["t"], r["h"], r["s"]]
            ok = ok and None not in o and 0 <= o[0] <= o[1] <= o[2] < 100 and (r["c"] is None or r["c"] >= o[1]) and 0 <= r["p"] <= 40 and 1 <= r["rk"] <= r["of"] == len(y) and r["dd"] == q["dd"]      # his draft-day odds are fixed
            if not ok: bad.append(f"{p}: {r['n']} went from {q['g']} of {q['k']} games to {r['g']} of {r['k']}, odds {o}")
    return bad


def turned(old, new):
    """`odd` for the first run of a new season (seasons.NOW moved on, Dec 31 2026): a class nobody has seen comes in, last season's becomes a past one. Its rookie year has to be over by then, and every class the page had stays as it was
    but for what only the season under way has: his team's games (k), and his odds after each game to a decimal (v), whole numbers from then on"""
    bad = [f"{k} changed" for k in sorted(set(old) | set(new)) if k not in ("through", "pos", "season") and old.get(k) != new.get(k)]; now = new["season"]
    if not 1 <= new["through"] <= 18: bad.append(f"it starts at Week {new['through']}")
    if set(old["pos"]) != set(new["pos"]): return bad + ["the positions changed"]
    for p, a in old["pos"].items():
        b = new["pos"][p]; bad += [f"{p}: {k} changed" for k in sorted(set(a) | set(b)) if k not in ("rows", "matrix", "over") and a.get(k) != b.get(k)]; still = lambda v: [{k: x for k, x in m.items() if k != "now"} for m in v["matrix"]]
        if a["fields"] != b["fields"]: continue
        if not a["over"]: bad.append(f"{p}: the rookie year of {old['season']} isn't finished on the page: refit.py comes first"); continue
        plain = lambda r: {**r, "k": None, "v": [int(x) for x in r["v"]]}; A, B = ([dict(zip(v["fields"], r)) for r in v["rows"]] for v in (a, b)); past, mine = [plain(r) for r in B if r["yr"] != now], [r for r in B if r["yr"] == now]
        if still(a) != still(b) or [plain(r) for r in A] != past: bad.append(f"{p}: a class before {now} changed")
        if not mine: bad.append(f"{p}: nobody in the class of {now}")
        if {m["tier"]: m["now"].get(str(now)) for m in b["matrix"]} != {m["tier"]: sum(r["tier"] == m["tier"] for r in mine) for m in b["matrix"]}: bad.append(f"{p}: the tier table doesn't count the class of {now}")
        for r in mine:
            o = [r["t"], r["h"], r["s"]]
            if not (None not in o and 0 <= o[0] <= o[1] <= o[2] < 100 and 0 <= r["k"] <= new["through"] and r["g"] + r["os"] + r["hu"] + r["be"] == r["k"] and 0 <= r["p"] <= 40 and 1 <= r["rk"] <= r["of"] == len(mine)): bad.append(f"{p}: {r['n']} comes in with {r['g']} of {r['k']} games, odds {o}")
    return bad


def fetch(raw, now, rel):
    """this season's files and the ones for every season, four tries each"""
    os.makedirs(raw, exist_ok=True)
    for name, url in [(f, u) for _, f, _, u in SOURCES] + EVERY:
        p = os.path.join(raw, name.format(now))
        for n in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(f"{rel}/{url.format(now)}", headers={"User-Agent": "dynasty-trade-calc-refresh"}), timeout=180) as r, open(p + ".new", "wb") as f: f.write(r.read())
                break
            except Exception as e:      # a dropped connection has many names
                if n == 3: raise
                print(f"retry {name.format(now)}: {e}"); time.sleep(5 * (n + 1))
        os.replace(p + ".new", p)


def run(*a): subprocess.run([sys.executable, os.path.join(HERE, a[0]), *a[1:]], check=True)
def stop(why): print(f"::error::{why}", flush=True); sys.exit(1)
def stamp(season, week, games): json.dump(dict(season=season, week=week, games=games, weeks=hashes()), open(STAMP, "w"), indent=1)


def weekly(raw, now, last_slot):
    """the Tuesday job, after its download. Ends the program itself when something is wrong"""
    page = json.load(open(PAGE, encoding="utf-8")); still = f"Rookies 2.0 Beta: still through Week {page['through']}."; n, week, miss, part = gaps(raw, now)
    if miss or part:
        if last_slot: stop(f"{still} Not in yet: {lacking(miss, part)}. Run this workflow again once it is: no box to tick.")
        print(f"::warning::{still} Not in yet: {lacking(miss, part)}. The next run tries again."); return
    print(f"{now}: all {n} games through week {week} have stats, snap counts, rosters and injury reports for both teams", flush=True); F = [os.path.join(HERE, f"{p}_{k}.csv") for k in ("weeks", "rookies", "current") for p in POS] + [STAMP, PAGE]; was = {f: open(f, "rb").read() for f in F}
    def back(why):
        for f, b in was.items(): open(f, "wb").write(b)
        stop(f"{still} Not updated: {why}.")
    try:
        run("season.py", raw)
        if all(open(f, "rb").read() == was[f] for f in F[:8]) and json.loads(was[STAMP])["week"] == week: print(f"nothing new: the page is through Week {page['through']}"); return
        wrong = [f"{p.upper()} {x}" for p, f in zip(POS, F) for x in earlier(was[f].decode(), open(f, encoding="utf-8").read(), now)]
        if wrong: back("; ".join(wrong))
        stamp(now, week, n); run("current.py", "--season"); run("make_beta_json.py"); wrong = odd(page, json.load(open(PAGE, encoding="utf-8")))
    except subprocess.CalledProcessError as e: back(f"{os.path.basename(e.cmd[1])} stopped with an error (see above)")
    if wrong: back("; ".join(wrong[:5]) + (f"; and {len(wrong) - 5} more" if len(wrong) > 5 else ""))
    print(f"Rookies 2.0 Beta: through Week {week} (was {page['through']})")


def main():
    raw, C = os.path.abspath(sys.argv[1]), constants(); now = C["NOW"]
    if "--all" in sys.argv:
        bad = 0
        for y in range(C["FIRST"], now + 1): n, w, miss, part = gaps(raw, y); bad += bool(miss and y >= 2011); print(f"{y}: {n} games through week {w}" + ("" if not miss else "; missing " + ", ".join(f"week {a} {b} {c}" for a, b, c in miss)))
        sys.exit(1 if bad else 0)
    if "--check" not in sys.argv: fetch(raw, now, C["REL"])
    if "--weekly" in sys.argv:
        if begun(raw, now + 1): stop(f"The season of {now + 1} has begun and Rookies 2.0 is still on {now}'s rookies. Set NOW = {now + 1} in scripts/predraft/seasons.py, nothing else, and run this workflow again")
        return weekly(raw, now, "--last-slot" in sys.argv)
    n, week, miss, part = gaps(raw, now)
    if miss or part: sys.exit("NOT BUILT. " + lacking(miss, part))
    print(f"{now}: all {n} games through week {week} have stats, snap counts, rosters and injury reports for both teams")
    if "--check" in sys.argv: return
    run("build.py", raw); run("season.py", raw); stamp(now, week, n); run("current.py"); run("make_beta_json.py")      # season.py once more: it fills in Year 1 at the season's end, which build.py leaves blank


if __name__ == "__main__": main()
