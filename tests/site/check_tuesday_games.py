"""Self-test of the Tuesday refresh's missing-game check (scripts/refresh/check_games.py) and of the workflow that obeys it
(.github/workflows/stats-refresh.yml). Dec 22 2026, owner. Made-up files only, no network, no pandas.
A finished game whose stats aren't posted yet makes both teams' players look as if they sat it out.
  1. the rule: everything in; a game with no stats for both teams, for one, or for a team that was shut out; half a game (enough rows, too few points: a
     count alone passes it); a safety nobody is credited with (2 points, fine); no snap counts; files not posted yet; a game
     with no final score and a playoff game (no gap); next season's schedule already up; old team codes
  2. the command: what it writes for the workflow, with and without --stale-ok, and an error instead of a go when a column is gone
  3. the workflow, walked step by step on its own if: lines and its own command: a Tuesday slot with a gap builds nothing and
     stays green; Wednesday's and a manual run with a box ticked build and end red; a manual run with no box holds; a check that
     breaks doesn't stop the site and ends red; and the rookie tabs aren't recorded as built when a game was missing
usage: python3 tests/site/check_tuesday_games.py [repo root]"""
import csv, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
SCRIPT = os.path.join(ROOT, "scripts", "refresh", "check_games.py")
FLOW = os.path.join(ROOT, ".github", "workflows", "stats-refresh.yml")
sys.path.insert(0, os.path.dirname(SCRIPT))
import check_games as C  # noqa: E402

res = []
def ok(msg, cond, extra=""):
    res.append(bool(cond)); print(f"{'ok  ' if cond else 'FAIL'} {msg}{'' if cond or not extra else ' :: ' + str(extra)}")

PTS = ["rushing_tds", "receiving_tds", "special_teams_tds", "def_tds", "fumble_recovery_tds", "fg_made", "pat_made",
       "rushing_2pt_conversions", "receiving_2pt_conversions", "def_safeties"]
GAMES = [(1, "NE", 10, "KC", 24), (1, "DAL", 17, "LV", 3), (2, "KC", 20, "DAL", 9), (2, "LV", 0, "NE", 13)]   # week, away, its points, home, its points
made = []


def made_up(no_stats=(), half=(), no_snaps=(), short=None, unplayed=(), drop=None, files=("stats", "snaps"), extra_games=(), alias=None):
    """one season of two weeks and four teams. no_stats / half / no_snaps: (week, team); short: {(week, team): points left out};
    unplayed: weeks with no scores; drop: a stats column to leave out; alias: {code: the code the schedule uses}"""
    d = tempfile.mkdtemp(prefix="tuesday-"); made.append(d); alias = alias or {}
    def put(f, head, rows):
        with open(os.path.join(d, f), "w", newline="") as h:
            w = csv.writer(h); w.writerow(head); w.writerows(rows)
    al = lambda t: alias.get(t, t)
    put("games.csv", ["game_id", "season", "game_type", "week", "away_team", "away_score", "home_team", "home_score"],
        [[f"2026_{w:02d}_{a}_{h}", 2026, "REG", w, al(a), "" if w in unplayed else sa, al(h), "" if w in unplayed else sh] for w, a, sa, h, sh in GAMES] + list(extra_games))
    rows, snaps = [], []
    for w, a, sa, h, sh in GAMES:
        for t, s in ((a, sa), (h, sh)):
            if w in unplayed: continue
            if (w, t) not in no_snaps: snaps += [["REG", w, t]] * 40
            if (w, t) in no_stats: continue
            s -= (short or {}).get((w, t), 0); s = s // 2 if (w, t) in half else s
            td = s // 7; fg = (s - 7 * td) // 3; left = s - 7 * td - 3 * fg      # any score as touchdowns with their kicks, field goals and loose points
            vals = {"receiving_tds": td, "pat_made": td + left, "fg_made": fg}
            rows += [["REG", w, t] + [vals.get(c, 0) for c in PTS]] + [["REG", w, t] + [""] * len(PTS)] * 29
    cols = ["season_type", "week", "team"] + PTS; keep = [i for i, c in enumerate(cols) if c != drop]
    if "stats" in files: put("stats_player_week_2026.csv", [cols[i] for i in keep], [[r[i] for i in keep] for r in rows])
    if "snaps" in files: put("snap_counts_2026.csv", ["game_type", "week", "team"], snaps)
    return d


def gaps(d):
    g, s, n = (os.path.join(d, f) for f in ("games.csv", "stats_player_week_2026.csv", "snap_counts_2026.csv"))
    return [(C.name(x), t) for x, t in C.no_stats(g, s)], [(C.name(x), t) for x, t in C.no_snaps(g, n)]


# ---------------------------------------------------------------- 1. the rule
KCD, LVNE = "KC at DAL, Week 2", "LV at NE, Week 2"
ok("everything in: no gap", gaps(made_up()) == ([], []), gaps(made_up()))
x = gaps(made_up(no_stats=[(2, "KC"), (2, "DAL")])); ok(f"a finished game with no stats: {x[0]}", x == ([(KCD, ["KC", "DAL"])], []), x)
x = gaps(made_up(no_stats=[(2, "LV")])); ok(f"no stats for a team that was shut out (its points add up, its rows don't): {x[0]}", x == ([(LVNE, ["LV"])], []), x)
x = gaps(made_up(no_stats=[(2, "DAL")])); ok(f"stats for one team only: {x[0]}", x == ([(KCD, ["DAL"])], []), x)
d = made_up(half=[(2, "KC"), (2, "DAL")]); x = gaps(d)
n = sum(r["week"] == "2" and r["team"] == "KC" for r in C.rows(os.path.join(d, "stats_player_week_2026.csv")))
ok(f"half a game: {x[0]}; {n} rows a team, so a row count alone ({C.MIN_ROWS}) passes it", x == ([(KCD, ["KC", "DAL"])], []) and n >= C.MIN_ROWS, x)
x = gaps(made_up(short={(2, "KC"): 2})); ok("a safety nobody is credited with (2 points short): not a gap", x == ([], []), x)
x = gaps(made_up(short={(2, "KC"): 3})); ok("a field goal short: a gap", x == ([(KCD, ["KC"])], []), x)
x = gaps(made_up(no_snaps=[(2, "LV"), (2, "NE")])); ok(f"stats but no snap counts: {x[1]}, and no gap in the stats", x == ([], [(LVNE, ["LV", "NE"])]), x)
x = gaps(made_up(files=())); ok("neither file posted yet (a season's first week): every finished game", [len(v) for v in x] == [4, 4], x)
x = gaps(made_up(unplayed=[2])); ok("week 2 has no final scores (not played, moved, called off): no gap", x == ([], []), x)
wc = [["2026_19_NE_KC", 2026, "WC", 19, "NE", 30, "KC", 31]]; x = gaps(made_up(extra_games=wc)); ok("a playoff game with no stats: not looked at", x == ([], []), x)
nxt = [["2027_01_NE_KC", 2027, "REG", 1, "NE", "", "KC", ""]]; d = made_up(extra_games=nxt)
ok(f"next season's schedule up, no game played: still {C.finished(os.path.join(d, 'games.csv'))[0]}", C.finished(os.path.join(d, "games.csv"))[0] == 2026 and gaps(d) == ([], []))
x = gaps(made_up(alias={"LV": "OAK"})); ok("the schedule says OAK, the stats LV: the same team", x == ([], []), x)


# ---------------------------------------------------------------- 2. the command
def run(d, *args):
    f = os.path.join(d, "out.txt"); open(f, "w").close()
    p = subprocess.run([sys.executable, SCRIPT, d, *args], capture_output=True, text=True, env={**os.environ, "GITHUB_OUTPUT": f})
    return p.returncode, dict(l.split("=", 1) for l in open(f).read().splitlines()), p.stdout


whole, gap = made_up(), made_up(no_stats=[(2, "KC"), (2, "DAL")], no_snaps=[(2, "KC"), (2, "DAL")])
broken = made_up(drop="fg_made")
c, o, t = run(whole); ok(f"all in: {o}", c == 0 and o == {"missing": "", "go": "true"} and "all 4 finished games (through Week 2)" in t, (c, o, t))
want = "KC at DAL, Week 2 (stats and snap counts)"
c, o, t = run(gap); ok(f"a gap: {o}, with a warning", c == 0 and o == {"missing": want, "go": "false"} and t.startswith("::warning::"), (c, o, t))
c, o, t = run(gap, "--stale-ok"); ok(f"the same with --stale-ok: {o}", c == 0 and o == {"missing": want, "go": "true"} and t.startswith("::warning::"), (c, o, t))
c, o, t = run(broken); ok(f"a column gone from the stats file: an error (exit {c}) and no go= line", c != 0 and o == {}, (c, o, t))


# ---------------------------------------------------------------- 3. the workflow
def read_steps():
    """[{name, id, if, coe, run}] of the live job, from the file's own lines (the site checks' python has no yaml module). The beta's job after it: check_rookies_refresh.py"""
    out, job = [], ""
    for l in open(FLOW, encoding="utf-8"):
        j = re.match(r"^  (\w+):$", l)
        if j: job = j[1]
        if job != "stats": continue
        m = re.match(r"^      - (?:name|uses|id): (.*)", l)
        if m: out.append(dict(name=m[1].strip(), id="", cond="", coe=False, run="")); body = False; continue
        if not out: continue
        m = re.match(r"^        (id|if|continue-on-error|run|uses|with|env): ?(.*)", l)
        if m:
            body = m[1] == "run"
            if m[1] == "id": out[-1]["id"] = m[2].strip()
            if m[1] == "if": out[-1]["cond"] = m[2].strip()
            if m[1] == "continue-on-error": out[-1]["coe"] = m[2].strip() == "true"
            if body and m[2].strip() != "|": out[-1]["run"] = m[2].strip()
        elif body and l.startswith("          "): out[-1]["run"] += l[10:]
    return out


STEPS = read_steps()
BUILDS = [s["id"] for s in STEPS if s["id"] and s["id"] not in ("games", "state")]
SLOTS = re.findall(r'^    - cron: "(.+)"', open(FLOW, encoding="utf-8").read(), re.M)


CLOCK = False       # (Dec 30) started by the clock (scripts/clock): the cron line comes in the slot box and GitHub's own is empty


def expr(e, outs, how, inputs, slot):
    """a GitHub expression, worked out: outputs, outcomes, inputs, the cron line, && || == !="""
    e = e.strip(); e = e[3:-2].strip() if e.startswith("${{") else e
    e = re.sub(r"!cancelled\(\)|always\(\)", "True", e).replace("&&", " and ").replace("||", " or ")
    e = re.sub(r"steps\.(\w+)\.outputs\.(\w+)", lambda m: repr(outs.get(m[1], {}).get(m[2], "")), e)
    e = re.sub(r"steps\.(\w+)\.outcome", lambda m: repr(how.get(m[1], "")), e)
    e = e.replace("inputs.slot", repr(slot if CLOCK else ""))
    slot = "" if CLOCK else slot
    e = re.sub(r"inputs\.(\w+)", lambda m: repr(m[1] in inputs), e).replace("github.event.schedule", repr(slot))
    assert not re.search(r"\b(steps|inputs|github|needs|env)\.", e), e
    return eval(e, {"__builtins__": {}})   # the workflow's own line, nothing from outside


def walk(d, slot="", inputs=()):
    """(ids of the steps that ran, does the run end red, the names of the steps that turned it red)"""
    outs, how, red, ran = {}, {}, [], []
    for s in STEPS:
        always = "cancelled()" in s["cond"] or "always()" in s["cond"]
        go = (always or not red) and (not s["cond"] or bool(expr(s["cond"], outs, how, inputs, slot)))
        if s["id"]: how[s["id"]] = "success" if go else "skipped"
        if not go: continue
        if s["id"]: ran.append(s["id"])
        if s["id"] == "games":      # the real command, with the arguments the workflow gives it
            args = re.sub(r"\$\{\{.*?\}\}", lambda m: expr(m[0], outs, how, inputs, slot), s["run"]).split()
            assert args[:3] == ["python", "scripts/refresh/check_games.py", "nflverse_raw"], args
            c, outs["games"], _ = run(d, *args[3:])
            if c: how["games"] = "failure"; red += [] if s["coe"] else [s["name"]]
        if s["id"] == "state": outs["state"] = dict(proj="true", rookies="true")     # a new week: both parts are behind
        if s["id"] == "report": outs["report"] = dict(wrote="true")
        if s["name"].startswith("Report a ") and "exit 1" in s["run"]: red.append(s["name"])
    return ran, bool(red), red


ALL = ["games", "state"] + BUILDS
ok(f"read from the workflow: {len(STEPS)} steps, {len(BUILDS)} that build something, {len(SLOTS)} slots", len(STEPS) > 20 and len(BUILDS) >= 14 and len(SLOTS) == 4, (len(STEPS), BUILDS, SLOTS))
names = [s["name"] for s in STEPS]; at = lambda t: next(i for i, n in enumerate(names) if n.startswith(t))
ok("the check sits between the download and the first build", at("Download nflverse") < at("Are the stats in") < at("Build data/stats"))
wed = SLOTS[-1]; ok("the last slot is Wednesday's", wed.endswith(" 3") and all(s.endswith(" 2") for s in SLOTS[:-1]), SLOTS)
for s in SLOTS:
    r, red, why = walk(whole, s); ok(f"all in, slot {s}: every step runs, green", sorted(r) == sorted(ALL) and not red, (sorted(set(ALL) - set(r)), why))
for s in SLOTS[:-1]:
    r, red, why = walk(gap, s); ok(f"a gap, slot {s}: nothing is built, green", r == ["games"] and not red, (r, why))
CLOCK = True
for s in SLOTS:
    r, red, why = walk(gap, s); ok(f"a gap, slot {s} started by the clock: as when GitHub starts it", (sorted(r) == sorted(ALL) and red) if s == wed else (r == ["games"] and not red), (r, why))
CLOCK = False
G = "Report a game built without its stats"
r, red, why = walk(gap, wed); ok("a gap on Wednesday: everything is built and the run ends red", sorted(r) == sorted(ALL) and why == [G], (r, why))
r, red, why = walk(gap); ok("a gap, manual run with no box ticked: holds", r == ["games"] and not red, (r, why))
for b in ("stale_ok", "force_proj", "force_rookies"):
    r, red, why = walk(gap, inputs=[b]); ok(f"a gap, manual run with {b} ticked: builds and ends red", set(BUILDS) <= set(r) and why == [G], (r, why))
r, red, why = walk(broken, SLOTS[0]); ok("the check itself breaks: the site is still built, and the run ends red", sorted(r) == sorted(ALL) and why == [G], (r, why))
rec = next(s["run"] for s in STEPS if s["id"] == "rgate")
def recorded(missing):
    t = subprocess.run(["bash", "-e", "-c", "python() { echo \"$@\"; }\n" + rec], capture_output=True, text=True, env={**os.environ, "MISSING": missing})
    return t.returncode == 0 and "--mark-rookies" in t.stdout
ok("the rookie tabs are recorded as built when every game was in, and not when one was missing", recorded("") and not recorded(want), rec)

for d in made: shutil.rmtree(d, ignore_errors=True)
print(f"\n## The Tuesday refresh's missing-game check: {sum(res)} of {len(res)} passed")
sys.exit(0 if all(res) else 1)
