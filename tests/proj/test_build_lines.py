"""build_lines.py keeps a posted line when the source goes blank (Dec 21 2026). Usage: python3 tests/proj/test_build_lines.py [repo root]"""
import json, os, shutil, subprocess, sys, tempfile
import pandas as pd

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
HEAD = "season,week,game_type,gameday,gametime,home_team,away_team,spread_line,total_line,roof,home_score,away_score\n"
fails, n_checks = [], [0]
ok = lambda n, c, d="": (n_checks.__setitem__(0, n_checks[0] + 1), print(("ok   " if c else "FAIL ") + n + ("" if c else f"  ({d})")), None if c else fails.append(n))


def run(d, games):
    with open(os.path.join(d, "games.csv"), "w") as f:
        f.write(HEAD + "".join(",".join(map(str, g)) + "\n" for g in games))
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/proj/build_lines.py"), d, os.path.join(d, "lines.json")], capture_output=True, text=True, env={**os.environ, "PROJ_OFFSEASON": "1"})
    if p.returncode:
        raise SystemExit(p.stderr)
    return {(r[0], r[1]): r for r in json.load(open(os.path.join(d, "lines.json")))["g"]}, p.stdout


G = lambda wk, h, a, sp="", tot="", hs="", as_="", y=2026: (y, wk, "REG", f"{y}-12-24", "13:00", h, a, sp, tot, "outdoors", hs, as_)
with tempfile.TemporaryDirectory() as d:
    r, _ = run(d, [G(15, "PHI", "NYG", -3, 44, 20, 17), G(16, "PHI", "HOU", -8.5, 39.5), G(16, "CHI", "GB", 3.5, 49.5), G(16, "SEA", "LA", 3.5, 40.5), G(17, "DAL", "WAS")])
    ok("first run: posted lines written, an unposted game stays blank", r[(16, "PHI")][3:5] == [-8.5, 39.5] and r[(17, "DAL")][3] is None, r)
    r, o = run(d, [G(15, "PHI", "NYG", -3, 44, 20, 17), G(16, "PHI", "HOU"), G(16, "CHI", "GB", 4.5, 48.5), G(16, "SEA", "LA", "", 41.5), G(17, "DAL", "WAS")])
    ok("source blank: the posted line is kept", r[(16, "PHI")][3:5] == [-8.5, 39.5], r[(16, "PHI")])
    ok("source has a newer line: it wins", r[(16, "CHI")][3:5] == [4.5, 48.5], r[(16, "CHI")])
    ok("half a line at the source: the whole old line, not a mix", r[(16, "SEA")][3:5] == [3.5, 40.5], r[(16, "SEA")])
    ok("never posted: still blank", r[(17, "DAL")][3] is None and "2 kept" in o, o)
    j = json.load(open(os.path.join(d, "lines.json"))); first = j["kept"].get("16|PHI|HOU")
    ok("kept list: the two kept games, each with a date; not the others", set(j["kept"]) == {"16|PHI|HOU", "16|SEA|LA"} and first, j["kept"])
    j["kept"]["16|PHI|HOU"] = "2026-12-20T17:33Z"; json.dump(j, open(os.path.join(d, "lines.json"), "w"))
    run(d, [G(16, "PHI", "HOU"), G(16, "SEA", "LA", 3, 41)]); j = json.load(open(os.path.join(d, "lines.json")))
    ok("blank again: the first date stays; a line that is back leaves the list", j["kept"] == {"16|PHI|HOU": "2026-12-20T17:33Z"}, j["kept"])
    # build_proj.py's side: the schedule itself is filled from the file
    sys.path.insert(0, os.path.join(ROOT, "scripts/proj")); sys.argv = ["build_proj.py", d, os.path.join(d, "proj.json")]; from build_proj import fill_games, log_lines
    # the line log: an old log without the column is upgraded, a filled line is marked, and it still reads as one table
    lg = os.path.join(d, "lines-log.csv"); shutil.copy(os.path.join(ROOT, "data/lines-log.csv"), lg); o = pd.read_csv(lg); o7 = o[[c for c in o.columns if c != "kept"]]; o7.to_csv(lg, index=False)
    sn = pd.DataFrame([dict(run="r1", season=2026, week=16, home_team="PHI", away_team="HOU", spread_line=-8.5, total_line=39.5), dict(run="r1", season=2026, week=16, home_team="SEA", away_team="LA", spread_line=1.0, total_line=40.0)])
    log_lines(lg, sn, ["16|PHI|HOU"]); log_lines(lg, sn.assign(run="r2"), []); n = pd.read_csv(lg)
    ok("line log: old rows unchanged and marked 0", n[o7.columns][:len(o7)].equals(o7) and (n.kept[:len(o7)] == 0).all())
    ok("line log: only the filled line is marked", n.kept[len(o7):].tolist() == [1, 0, 0, 0], n.tail(4).to_dict("list"))
    log_lines(os.path.join(d, "new.csv"), sn, ["16|PHI|HOU"]); ok("line log: a new file starts with the column", pd.read_csv(os.path.join(d, "new.csv")).kept.tolist() == [1, 0])
    q = pd.DataFrame([dict(season=2026, week=16, home_team="PHI", away_team="HOU", spread_line=None, total_line=None, home_score=None), dict(season=2026, week=16, home_team="SEA", away_team="LA", spread_line=1.0, total_line=40.0, home_score=None),
                      dict(season=2026, week=15, home_team="PHI", away_team="NYG", spread_line=None, total_line=None, home_score=20.0), dict(season=2025, week=16, home_team="PHI", away_team="HOU", spread_line=None, total_line=None, home_score=None)]).astype({"spread_line": float, "total_line": float})
    s = fill_games(q, os.path.join(d, "lines.json"), 2026)
    ok("projections: a blank game is filled, a posted one left alone", q.spread_line[0] == -8.5 and q.total_line[0] == 39.5 and q.spread_line[1] == 1.0 and list(s) == ["16|PHI|HOU"], q.to_dict("list"))
    ok("projections: a finished game and another season stay blank", q.spread_line[2:].isna().all(), q.spread_line.tolist())
    q2 = q.assign(spread_line=float("nan")); ok("projections: no file, nothing filled, no error", fill_games(q2, os.path.join(d, "none.json"), 2026) == [] and q2.spread_line.isna().all())
    r, _ = run(d, [G(16, "PHI", "HOU", "", "", 24, 10), G(16, "CHI", "NYG")])
    ok("a finished game isn't filled in", r[(16, "PHI")][3] is None, r[(16, "PHI")])
    ok("a different opponent isn't matched", r[(16, "CHI")][3] is None, r[(16, "CHI")])
    run(d, [G(1, "PHI", "HOU", -2, 40)]); r, _ = run(d, [G(1, "PHI", "HOU", y=2027)])
    ok("last season's file fills nothing", r[(1, "PHI")][3] is None, r[(1, "PHI")])
print(f"\n## build_lines: {n_checks[0] - len(fails)} of {n_checks[0]} passed"); sys.exit(1 if fails else 0)
