"""One command to bring the Rookies 2.0 Beta tab up to date, and the check that has to pass first.

    python3 refresh.py RAW_DIR            # this season's five files fresh, the check, then build.py, current.py, ladder.py and make_beta_json.py
    python3 refresh.py RAW_DIR --check    # the check alone, on the files as they are
    python3 refresh.py RAW_DIR --all      # the check on every season the models use

The check (Dec 22 2026, from Fable's review): every finished regular-season game has its stats, snap counts and a roster for both teams, and the last week played is over. The first build mixed a weekly file from Monday night with a schedule
from Tuesday morning, so New England's and Kansas City's rookies counted as not playing. Comparing with the live rookie file can't see that when the two files are on different weeks or share the gap. The schedule can.
Stats and snap counts are checked by the live Tuesday refresh's own rule (scripts/refresh/check_games.py, N175): enough rows, and stats whose points add up to the final score, so half a game can't pass. The roster needs ROSTER rows a team.
A game that never gets a final score, called off say, leaves its week unfinished, and nothing is built from then on until the schedule drops the game (it dropped the only one so far, Buffalo at Cincinnati in 2022).
It leaves source_check.json: the season, the week, the games, and the hashes of the week files built from them. make_beta_json.py won't write the page's data without a match. The check itself needs only the standard library, so the site checks can run it.
"""
import ast, collections, csv, hashlib, json, os, subprocess, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, "..", "..", "refresh")); import check_games as LIVE
STAMP = os.path.join(HERE, "source_check.json"); POS = ["wr", "rb", "te", "qb"]
ROSTER = 40      # roster rows for a team in a finished game; the fewest in any since 2002 is 51 (NUMBERS.md N174)
SOURCES = [("stats", "nfl_week_{}.csv", 1999, "stats_player/stats_player_week_{}.csv"), ("snap counts", "snaps_{}.csv", 2013, "snap_counts/snap_counts_{}.csv"), ("roster", "roster_week_{}.csv", 2002, "weekly_rosters/roster_weekly_{}.csv")]


def constants():
    """build.py's own team codes, address and seasons, read without importing it (it needs pandas)"""
    out = {}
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
        have = collections.Counter((int(r["week"]), code(r["team"])) for r in rows(f.format(season)) if r["game_type"] == "REG"); miss += [(w, t, name) for w, t in sorted(want) if have[(w, t)] < ROSTER]
    return len(want) // 2, max((w for w, _ in want), default=0), miss, sorted(w for w, v in weeks.items() if v == {True, False})


def hashes(): return {p: hashlib.sha256(open(os.path.join(HERE, f"{p}_weeks.csv"), "rb").read()).hexdigest() for p in POS}


def passed(season, week):
    """why the page's data can't be written, or nothing: called by make_beta_json.py"""
    if not os.path.exists(STAMP): return "no source_check.json: run refresh.py"
    s = json.load(open(STAMP)); return "" if (s["season"], s["week"]) == (season, week) and s["weeks"] == hashes() else "the week files aren't the ones the schedule check passed on: run refresh.py"


def main():
    raw, C = sys.argv[1], constants(); now = C["NOW"]
    if "--all" in sys.argv:
        bad = 0
        for y in range(C["FIRST"], now + 1): n, w, miss, part = gaps(raw, y); bad += bool(miss and y >= 2011); print(f"{y}: {n} games through week {w}" + ("" if not miss else "; missing " + ", ".join(f"week {a} {b} {c}" for a, b, c in miss)))
        sys.exit(1 if bad else 0)
    if "--check" not in sys.argv:
        for name, url in [(f, u) for _, f, _, u in SOURCES] + [("injuries_{}.csv", "injuries/injuries_{}.csv"), ("games.csv", "schedules/games.csv")]: p = os.path.join(raw, name.format(now)); urllib.request.urlretrieve(f"{C['REL']}/{url.format(now)}", p + ".new"); os.replace(p + ".new", p)
    n, week, miss, part = gaps(raw, now)
    if miss or part: sys.exit("NOT BUILT. " + "; ".join(([f"finished games with no {k}: " + ", ".join(f"week {w} {t}" for w, t, m in miss if m == k) for k in dict.fromkeys(m for _, _, m in miss)]) + [f"week {w} isn't over" for w in part]))
    print(f"{now}: all {n} games through week {week} have stats, snap counts and rosters for both teams")
    if "--check" in sys.argv: return
    run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, a[0]), *a[1:]], check=True); run("build.py", raw); json.dump(dict(season=now, week=week, games=n, weeks=hashes()), open(STAMP, "w"), indent=1); run("current.py"); run("ladder.py"); run("make_beta_json.py")


if __name__ == "__main__": main()
