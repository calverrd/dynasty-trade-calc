#!/usr/bin/env python3
"""Brings the redraft / keeper site into this repo, in a folder of its own (ONE_SITE_PLAN.md, step 1). It can be run again: the folder is made new from the version named,
so everything that has to change on the way in is written here, and nowhere else.

    python3 scripts/onesite/move_in.py REDRAFT_REPO REF [--own-data]      REF: a commit, a branch or a tree of that repo
    python3 scripts/onesite/move_in.py REDRAFT_REPO REF --selftest      writes nothing here: some forty things changed on their side, one at a time, each has to stop the run; a run done twice changes nothing

--own-data   its copies of the files both sites have come along and are read. This is the copy that has to show the same numbers as the old address.
without it   those files are read from this repo's data/ (SHARED), its copies stay behind, and so do the scripts that made them (OURS).

An edit that doesn't find its place exactly as often as it says stops the run before anything is written."""
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BOX = "redraft"

# What stays behind, and why
DROP = {
    ".gitignore": "ours has the same lines, and node_modules/ is added to it",
    ".nojekyll": "an empty switch for a site's root",
}
# What gets another name
NAME = {"CLAUDE.md": "HANDOFF.md"}      # an agent working in the folder would read its rules, and two of them say never to touch this repo
MOVED_NOTE = "> This was the redraft site's own CLAUDE.md. It moved in with the site and is history now: this repo's CLAUDE.md and AGENTS.md are the rules, also in this folder.\n\n"

# The files both sites have (ONE_SITE_PLAN.md). Ours hold everything its own do (compared Dec 31 2026). Two of the plan's nine stay its own: the season being played and the list of
# seasons. Its job makes them every morning, ours on Tuesdays and Wednesdays, so Buy & Sell, the Waiver Wire and its Stats page would run days behind on ours. depth.json isn't
# here either: ours lies in the root, and its own comes out of the build that makes its players.json
SHARED = re.compile(r"^data/(?:proj|lines|venues|weather-effect|sleeper-names|depth-chart|stats/2025)\.json$")      # add/where.mjs has the same list, with every finished season

# Scripts that only made those files, or that ours have a newer copy of, and their tests: ours run instead
OURS = [f"scripts/proj/{x}" for x in ("README.md build_lines.py build_proj.py build_streamers.py build_venues.py fetch_fp_ecr.py fetch_props.py kdst_log.py mix.py mix_model.json props_implied.py "
                                      "ranges.py scorecard.py stadiums.json stream_grade.py weather.py wx.py").split()]
OURS += [f"tests/proj/{x}.py" for x in ("check_asof_leakage check_props_match test_dec22_fixes test_fetch_fp_ecr test_fetch_props test_kdst test_mix test_props_implied test_ranges test_role_priors "
                                        "test_two_way test_venues test_weather test_wx").split()] + ["tests/proj/fixtures/mix_parity.json", "tests/site/fixtures/wx_classes.json"]

# Its five jobs. The three timed ones were written anew for this repo's clock (add/workflows); its checks became a job of site-checks.yml's kind; the gate is pressed by hand. Each new file was made from the
# version of its old one with this sha256: when that changes, the run stops until somebody has looked at what changed there and brought it over
JOBS = {
    "build-data.yml": ("redraft-data.yml", "8f86b4e14520a68ee91889532dd0a8a6287b605e817ce71b21424dd4b6fc708b"),
    "week-refresh.yml": ("redraft-refresh.yml", "5b4c3bf883b8e4a3d963b0c284dd4fd1f81c8b64aeb31c561690ca397de0a805"),
    "snapshot-sleeper.yml": ("redraft-snapshot.yml", "42423a796658a21e56dbac49ebdcdfbff5989e68899e97ad391f87e1f6aafe69"),
    "checks.yml": ("redraft-checks.yml", "eebf6f9744b824f295f606264dfd4e36aa98b69a2e1a0216427483a793c51ee9"),
    "phase1-gate.yml": ("redraft-gate.yml", "f87e7e43303407930b36083551ad9c5f0a91ba90376d59c48b825d24efbed0a2"),
}
# (file, what is there, what goes in its place, how often it is there)
FLOWS = [
    ("tests/site/moments.mjs", "path.join(root, '.github/workflows', wf)", "path.join(root, '../.github/workflows', { 'build-data.yml': 'redraft-data.yml', 'week-refresh.yml': 'redraft-refresh.yml' }[wf])", 1),
    # it looked at the steps that build the projections, lines and stadiums: this repo's own jobs do that (proj-refresh.yml), and the folder's job must not
    ("tests/site/check_stats_page.mjs", "// build-data.yml: a failed projections build doesn't stop the betting lines (Gemini, Dec 19), nor the schedule with its stadiums (Dec 23)\n{ const wf = fs.readFileSync(path.join(ROOT, '.github/workflows/build-data.yml'), 'utf8');\n  const step = wf.slice(wf.indexOf('build_proj.py /tmp/nflverse_raw') - 200, wf.indexOf('build_venues.py /tmp/nflverse_raw') + 120);\n  ok(/build_proj\\.py[^\\n]*\\|\\| err=1/.test(step) && /build_lines\\.py[^\\n]*\\|\\| err=1/.test(step) && /build_venues\\.py[^\\n]*\\|\\| err=1/.test(step) && /exit \\$err/.test(step), 'workflow: projections, lines and the schedule each run whatever the others did; the step still fails on any');\n  // (Dec 24, Gemini's review of the Weather page) the build reads the last proj.json from where it writes the new one: teams that have played keep their numbers and the forecast they kicked off with\n  ok(/cp data\\/proj\\.json data\\/lines\\.json \\/tmp\\/projout\\/[\\s\\S]*python3 scripts\\/proj\\/build_proj\\.py \\/tmp\\/nflverse_raw \\/tmp\\/projout\\/proj\\.json/.test(wf), 'workflow: the projections build starts from the last proj.json'); }\n\n",
     "// the projections, lines and stadiums are this repo's own (proj-refresh.yml): the folder's daily job doesn't build a second set\n{ const wf = fs.readFileSync(path.join(ROOT, '../.github/workflows/redraft-data.yml'), 'utf8'); ok(!/build_proj\\.py|build_lines\\.py|build_venues\\.py/.test(wf) && /build_ros\\.py/.test(wf), 'workflow: no second build of the projections, lines and stadiums'); }\n\n", 1),
    ("tests/site/check_weather.mjs", "J('tests/site/fixtures/wx_classes.json')", "JSON.parse(fs.readFileSync(path.join(ROOT, '../tests/site/fixtures/wx_classes.json'), 'utf8'))", 1),      # this repo's own fixture
    ("tests/site/check_audit_page.mjs", "chromium.launch()", "chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {})", 1),
    ("tests/report/test_report_redraft.py", 'os.path.join(ROOT, ".github/workflows/build-data.yml")', 'os.path.join(ROOT, "../.github/workflows/redraft-data.yml")', 1),
    ("tests/proj/test_snapshot_values.py", 'os.path.join(ROOT, ".github", "workflows", "build-data.yml")', 'os.path.join(ROOT, "..", ".github", "workflows", "redraft-data.yml")', 1),
    ("tests/proj/test_snapshot_values.py", '"git add data/snapshots/values"', '"for p in data/snapshots/values "', 1),
]

# Everything outside a browser that opens a file by its path asks add/where.mjs (Python: ours()), which knows both places
SERVE = "f = path.join(ROOT, u === '/' ? 'index.html' : u)"
WHERE = [
    ("tests/site/check_shell.mjs", SERVE, "f = whereIs(ROOT, u === '/' ? 'index.html' : u)", 1),
    ("tests/site/check_draft_page.mjs", SERVE, "f = whereIs(ROOT, u === '/' ? 'index.html' : u)", 1),
    ("tests/site/check_guide_page.mjs", SERVE, "f = whereIs(ROOT, u === '/' ? 'index.html' : u)", 1),
    ("tests/site/check_preseason_page.mjs", SERVE, "f = whereIs(ROOT, u === '/' ? 'index.html' : u)", 1),
    ("tests/site/check_audit_page.mjs", SERVE, "f = whereIs(ROOT, u === '/' ? 'index.html' : u)", 1),
    ("tests/site/check_moments.mjs", "f = path.join(ROOT, u === '/' ? '/index.html' : u)", "f = whereIs(ROOT, u === '/' ? '/index.html' : u)", 1),
    ("tests/site/check_weather.mjs", "f = path.join(ROOT, u === '/' ? '/index.html' : u)", "f = whereIs(ROOT, u === '/' ? '/index.html' : u)", 1),
    ("tests/site/check_weather.mjs", "J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'))", "J = f => JSON.parse(fs.readFileSync(whereIs(ROOT, f), 'utf8'))", 1),
    ("tests/site/check_models.mjs", "rd = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'))", "rd = f => JSON.parse(fs.readFileSync(whereIs(ROOT, f), 'utf8'))", 1),
    ("tests/site/check_models.mjs", "const f = path.join(ROOT, String(u).split('?')[0].replace(/^\\.\\//, ''));", "const f = whereIs(ROOT, String(u).split('?')[0]);", 1),
    ("tests/site/moments.mjs", "const D = f => readJson(path.join(FIX, 'data', f))", "const D = f => readJson(whereIs(FIX, `data/${f}`))", 1),
    ("tests/engines/check_moments_engine.mjs", "\nimport { gameClock,", "\nimport { fileURLToPath } from 'node:url';\nimport { gameClock,", 1),
    ("tests/engines/check_moments_engine.mjs", "const D = f => JSON.parse(fs.readFileSync(new URL(`../../data/${f}.json`, import.meta.url)))", "const D = f => JSON.parse(fs.readFileSync(whereIs(fileURLToPath(new URL('../..', import.meta.url)), `data/${f}.json`)))", 1),
    ("scripts/build_edges.mjs", "JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'))", "JSON.parse(fs.readFileSync(whereIs(ROOT, f), 'utf8'))", 1),
    ("scripts/build_edges.mjs", "rd(String(u).split('?')[0].replace(/^\\.\\//, ''))", "rd(String(u).split('?')[0])", 1),
] + [(f"tests/site/{x}.mjs", "!f.startsWith(ROOT)", "!inside(ROOT, f)", 1) for x in "check_shell check_draft_page check_guide_page check_preseason_page check_audit_page check_moments check_weather".split()]
IMPORTS = {"tests/site/check_shell.mjs": "whereIs, inside", "tests/site/check_draft_page.mjs": "whereIs, inside", "tests/site/check_guide_page.mjs": "whereIs, inside", "tests/site/check_preseason_page.mjs": "whereIs, inside",
           "tests/site/check_audit_page.mjs": "whereIs, inside", "tests/site/check_moments.mjs": "whereIs, inside", "tests/site/check_weather.mjs": "whereIs, inside", "tests/site/check_models.mjs": "whereIs",
           "tests/site/moments.mjs": "whereIs", "scripts/build_edges.mjs": "whereIs",
           "tests/engines/check_moments_engine.mjs": "whereIs"}

# The pages and the scripts ask for ours
PAGES = [
    # the old keeper page looked up one manager by a name typed into it: nobody's name is kept in this repo
    ("legacy/keeper.html", re.compile(r"const me = \(RAW\.users \|\| \[\]\)\.find\(u => \(u\.display_name \|\| ''\)\.toLowerCase\(\) === '[^']+'\);"), "const me = null;", 1),
    ("stats.html", "fetch(`./data/depth-chart.json?t=", "fetch(`../data/depth-chart.json?t=", 1),
    ("stats.html", "fetch('./data/sleeper-names.json'", "fetch('../data/sleeper-names.json'", 2),
    ("stats.html", "fetch('./data/lines.json'", "fetch('../data/lines.json'", 1),
    ("stats.html", "fetch(`./data/proj.json?t=", "fetch(`../data/proj.json?t=", 1),
    ("stats.html", "J('./data/venues.json')", "J('../data/venues.json')", 1),
    ("stats.html", "J('./data/weather-effect.json')", "J('../data/weather-effect.json')", 1),
    ("stats.html", "fetch(`data/stats/${y}.json`", "fetch(`${STATS.index && y < STATS.index.current ? '../' : ''}data/stats/${y}.json`", 1),      # a finished season: ours
    ("assets/js/config.js", "'./data/proj.json'", "'../data/proj.json'", 1),
    ("assets/js/config.js", "'./data/depth-chart.json'", "'../data/depth-chart.json'", 1),
    ("assets/js/config.js", "'./data/lines.json'", "'../data/lines.json'", 1),
]
# The orange Obsidian Glass look (owner, Dec 30 2026: "just replace the blue from the dynasty ui with orange", "keep blue for dynasty"): one more sheet after glass.css (add/obsidian.css), the hub's own
# light / dark switch, and what the site's tests say about the old solid orange tab
NL = "assets/js/newlook.js"
LOOK = [
    (NL, """      (document.head || h).appendChild(l);
    }
    if (!on && l && l.parentNode) l.parentNode.removeChild(l);
""", """      (document.head || h).appendChild(l);
      var o = document.createElement('link'); o.id = 'obsidian-css'; o.rel = 'stylesheet'; o.href = './assets/css/obsidian.css?v=0';   // the dynasty pages' surfaces, in orange (owner, Dec 30 2026)
      (document.head || h).appendChild(o);
    }
    if (!on && l && l.parentNode) { l.parentNode.removeChild(l); var ob = document.getElementById('obsidian-css'); if (ob) ob.parentNode.removeChild(ob); }
""", 1),
    (NL, "  glass(glassOn());\n  window.addEventListener('scroll'", """  /* Light or dark: the dynasty pages' own switch (the hub saves it in dtv_hub_state_v2), and the device's setting when that says "system" or nothing was ever picked.
     Until the pages moved in here nothing set the class, so they were always light. */
  var HUB = 'dtv_hub_state_v2', mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function theme() {
    var t = null; try { t = (JSON.parse(localStorage.getItem(HUB) || '{}') || {}).theme; } catch (e) { /* storage blocked, or not ours to read */ }
    document.documentElement.classList.toggle('dark', t === 'dark' || (t !== 'light' && !!mq && mq.matches));
  }
  theme(); if (mq && mq.addEventListener) mq.addEventListener('change', theme);
  window.addEventListener('storage', function (e) { if (e.key === HUB) theme(); });
  glass(glassOn());
  window.addEventListener('scroll'""", 1),
    # two marks that were the dynasty page's blue and had become orange: orange is "yours" on that chart, and blue isn't used here (check_stats_page.mjs), so violet
    ("stats.html", "[27, '#B85636', '25–27']", "[27, '#7c3aed', '25–27']", 1), ("stats.html", "['#ef4444', '#D97757', '#22c55e', '#eab308']", "['#ef4444', '#8b5cf6', '#22c55e', '#eab308']", 1),
    ("tests/site/check_shell.mjs", "=== 'rgb(184, 86, 54)', `${width}: open section in orange`)", "=== 'rgb(15, 23, 42)', `${width}: open section in the page's own ink, on a lit block`)", 1),
    ("tests/site/check_shell.mjs", "  await page.waitForFunction(() => getComputedStyle(document.querySelector('#tabs a[aria-current=\"page\"]')).backgroundColor === 'rgb(184, 86, 54)', null, { timeout: 5000 }).catch(() => {});\n", "", 1),
    ("tests/site/check_shell.mjs", "=== 'rgb(184, 86, 54)', `${width}: selected tab is Claude orange`)", "=== 'rgb(255, 255, 255)', `${width}: selected tab is a lit block (check_look.mjs has the rest)`)", 1),
    ("tests/site/check_shell.mjs", "/\\bacc\\b/.test(orange) && /rgb\\((184, 86, 54|160, 70, 40)\\)$/.test(orange), `${width}: Stats ${sub} draws, its button orange`", "/\\bacc\\b/.test(orange) && /rgb\\(255, 255, 255\\)$/.test(orange), `${width}: Stats ${sub} draws, its button lit`", 1),
    ("tests/site/check_stamps.mjs", "/glass\\.css\\?v=[0-9a-f]{8}'/.test(read('assets/js/newlook.js')), 'page scripts and the glass sheet are stamped'", "/glass\\.css\\?v=[0-9a-f]{8}'/.test(read('assets/js/newlook.js')) && /obsidian\\.css\\?v=[0-9a-f]{8}'/.test(read('assets/js/newlook.js')), 'page scripts and the two glass sheets are stamped'", 1),
]
PY_OURS = """

def ours(p):
    \"\"\"A data file both sites need: this folder's own copy if there is one (the tests make some), or this repo's (scripts/onesite/move_in.py, SHARED).\"\"\"
    own = os.path.join(ROOT, p)
    return own if os.path.exists(own) else os.path.join(ROOT, "..", p)

"""
# FantasyCalc's six dynasty lists are asked for by update-ktc.yml already (its terms: each query at most every 3 hours, and shared). The Keepers tab's next-year values read data/fc instead
DYNASTY_ROWS = '''def dynasty_rows(key: str) -> list:
    """FantasyCalc's dynasty list for one format, [[sleeperId, value]]: this repo's own copy (data/fc, once a day by update-ktc.yml). The tests' made-up answers come as FantasyCalc sends them."""
    d = os.environ.get("FC_FILES_DIR")
    if d:
        with open(os.path.join(d, f"fc-dyn-{key}.json"), "rb") as f:
            return [[r[0], r[1]] for r in build_fc(json.load(f))[0]]
    with open(os.path.join(DYNASTY_DIR, f"fc-{key}-none.json")) as f:
        raw = json.load(f)
    i, v = raw["fields"].index("sleeperId"), raw["fields"].index("val")
    return sorted(([str(r[i]), round(r[v])] for r in raw["players"] if r[i] and isinstance(r[v], (int, float)) and r[v] > 0), key=lambda r: -r[1])


def asked_lately(out_dir, now):
    """(the redraft lists, FantasyCalc's ids, when they were asked for) if that is under FC_WAIT_H hours ago, else None: a second run of the day (GitHub's late start after a red one, or the button) keeps what the first one got."""
    try:
        with open(os.path.join(out_dir, "values_redraft.json")) as f:
            v = json.load(f)
        with open(os.path.join(out_dir, "players.json")) as f:
            p = json.load(f)
        age = (now - datetime.fromisoformat(v["updated"].replace("Z", "+00:00"))).total_seconds()
        if not 0 <= age < FC_WAIT_H * 3600 or any(not v["formats"].get(k) for _, _, k in FORMATS):
            return None
        i = p["fields"].index("fc")
        return v["formats"], {sid: r[i] for sid, r in p["p"].items() if r[i]}, v["updated"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError):
        return None


def main() -> int:'''
SCRIPTS = [
    ("scripts/build_redraft_data.py", 'FC_DYN_URL = "https://api.fantasycalc.com/values/current?isDynasty=true&numQbs={qbs}&numTeams=12&ppr={ppr}"',
     'DYNASTY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "fc")', 1),
    ("scripts/build_redraft_data.py", "def main() -> int:", DYNASTY_ROWS, 1),
    # here a day can have two runs (the clock's, and GitHub's own late one after a red start): the second keeps to FantasyCalc's terms by itself
    ("scripts/build_redraft_data.py", "FC_DELAY_S = 1.0 ", "FC_WAIT_H = 3      # FantasyCalc's terms: each query refreshed at most every 3 hours\nFC_DELAY_S = 1.0 ", 1),
    ("scripts/build_redraft_data.py", "    formats, fc_ids = {}, {}\n    for i, (qbs, ppr, key) in enumerate(FORMATS):\n",
     "    lately = None if os.environ.get(\"FC_FILES_DIR\") else asked_lately(out_dir, datetime.now(timezone.utc))\n    formats, fc_ids, asked = lately or ({}, {}, now)\n"
     "    if lately:\n        print(f\"FantasyCalc was asked at {asked}, under {FC_WAIT_H} hours ago: its lists stay as they are\")\n"
     "    for i, (qbs, ppr, key) in enumerate([] if lately else FORMATS):\n", 1),
    ("scripts/build_redraft_data.py", 'write_json(vpath, {"updated": now, "source"', 'write_json(vpath, {"updated": asked, "source"', 1),
    ("scripts/build_redraft_data.py", """            raw = json.loads(read_local_or(FC_DYN_URL.format(qbs=qbs, ppr=ppr), "FC_FILES_DIR", f"fc-dyn-{key}.json"))
            rows, _ = build_fc(raw)
            if len(rows) < MIN_FC_DYN_ROWS:""", """            rows = dynasty_rows(key)
            if len(rows) < MIN_FC_DYN_ROWS:""", 1),
    ("scripts/build_redraft_data.py", "            dyn[key] = [[r[0], r[1]] for r in rows]\n", "            dyn[key] = rows\n", 1),
    ("scripts/build_redraft_data.py", """            pass   # offline test without dynasty files
""", """            if not os.environ.get("FC_FILES_DIR"):      # an offline test may have none
                failed.append(f"FantasyCalc dynasty {key}: data/fc has no copy")
""", 1),
    ("scripts/build_redraft_data.py", """            failed.append(f"FantasyCalc dynasty {key}: {e}")
        if not os.environ.get("FC_FILES_DIR"):
            time.sleep(FC_DELAY_S)
""", """            failed.append(f"FantasyCalc dynasty {key}: {e}")
""", 1),
    # Sleeper asks for its player list to be fetched once a day: the job downloads it once and both scripts read that file
    ("scripts/preseason/build_preseason.py", "    sp = get_json('https://api.sleeper.app/v1/players/nfl')\n",
     "    own = os.environ.get('SLEEPER_PLAYERS_FILE')      # the day's one copy (redraft-data.yml)\n    sp = json.load(open(own)) if own else get_json('https://api.sleeper.app/v1/players/nfl')\n", 1),
    ("scripts/proj/build_ros.py", 'ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))\n', 'ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))\n' + PY_OURS + "\n", 1),
    ("scripts/proj/build_ros.py", 'open(os.path.join(ROOT, "data/depth-chart.json"))', 'open(ours("data/depth-chart.json"))', 1),
    ("scripts/preseason/build_preseason.py", "ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))\n", "ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))\n" + PY_OURS + "\n", 1),
    ("scripts/preseason/build_preseason.py", "prev_path = os.path.join(ROOT, f'data/stats/{last}.json')", "prev_path = ours(f'data/stats/{last}.json')", 1),
    # a summer's refit, by hand: from September on the folder no longer holds the season just finished, and this repo's data/ does
    ("scripts/preseason/history.py", "open(f'{ROOT}/data/stats/2026.json')", "open(next(x for x in (f'{ROOT}/data/stats/2026.json', f'{ROOT}/../data/stats/2026.json') if os.path.exists(x)))", 1),
    ("scripts/build_kdst.py", 'sys.path.insert(0, os.path.join(HERE, "proj"))', 'sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "proj"))      # this repo\'s own', 1),
    ("scripts/proj/refresh_wx.py", "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))", 'sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts", "proj"))      # weather.py and wx.py: this repo\'s own', 1),
    ("tests/proj/test_refresh_wx.py", "HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)\nfrom test_wx import ROOT, UTC,",
     'ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))\n'
     'sys.path[:0] = [os.path.join(ROOT, "scripts", "proj"), os.path.join(ROOT, "..", "tests", "proj")]      # this repo\'s own test of the same weather\nfrom test_wx import UTC,', 1),
    ("tests/proj/test_refresh_wx.py", 'shutil.copy(os.path.join(ROOT, "data", f), self.d)', 'shutil.copy(os.path.join(ROOT, "..", "data", f), self.d)', 1),
    # the kicker and defense script reads one folder with the season's box scores (its own here) and the lines (ours): the check puts the two together
    ("tests/site/check_models.mjs", "import sys, json, importlib.util\\nsys.argv = ['kdst_log.py', '/none', 'data']\\ns = importlib.util.spec_from_file_location('m', 'scripts/proj/kdst_log.py');",
     "import sys, json, importlib.util, os, shutil, tempfile\\nd = tempfile.mkdtemp(); shutil.copytree('data/stats', d + '/stats'); shutil.copy('../data/lines.json', d)\\nsys.argv = ['kdst_log.py', '/none', d]\\n"
     "s = importlib.util.spec_from_file_location('m', '../scripts/proj/kdst_log.py');", 1),
    ("tests/proj/test_refresh_wx.py", 'os.path.join(ROOT, "data/weather-effect.json")', 'os.path.join(ROOT, "../data/weather-effect.json")', 1),
]

# What still names a shared file by the folder's own address, a season's file, or a script that stayed behind, after every edit: comments, the tests' made-up files, the folder's own season. Each was looked at
# (Jan 1 2027). Another line in a file, or a file that isn't here: something new over there reads one of them, and the run stops until somebody has looked (Fable, Jan 1: a new page that asked for the
# projections, a new script that opened the lines and a second address in config.js all came along without a word; and after that a season named by a sum, a new .cjs or .sh file, one ask swapped for
# another and importlib). Each file: how many, and the first eight letters of a sha256 over those lines. `--left` prints the list as it now is, with every line to read first
BEHIND = "|".join(sorted({x.split("/")[-1][:-3] for x in OURS if x.endswith(".py")}))
FILES = r"(?:proj|lines|venues|weather-effect|sleeper-names|depth-chart)\.json"
# by the file's own name, however the way to it is put together: a whole address, parts joined, a base and a helper (Fable, check 34). `../data/` is this repo's own folder: that is where they should ask
MENTION = re.compile(r"(?<!\.\./data/)(?<![\w-])" + FILES + r"|(?<!\.\./)data/stats(?!/index\.json)(?![\w-])|[\"']data[\"']\)?(?:, *| */ *)[\"']stats[\"'](?!(?:, *| */ *)[\"']index\.json)"
                     r"|(?:\bfrom |\bimport |(?:import_module|__import__)\( *[\"'](?:[\w.]*\.)?|(?<![\w-])-m[\"', ]+(?:[\w.]*\.)?)(?:" + BEHIND + r")\b|(?<!\.\./scripts/proj/)(?<!\.\./tests/proj/)(?<![\w-])(?:" + BEHIND + r")\.py\b")
QUIET = (".md", ".css", ".txt", ".gz", ".png", ".svg", ".ico", ".c", ".h")      # words, looks and data: nothing in them asks for a file. Every other kind is read
DATA = re.compile(r"^(?:data/|.*(?:^|/)(?:fixtures|out)/).*\.json$")      # a .json is data in these places; anywhere else it is settings, and an address in it is an ask (Fable, check 34)
quiet = lambda f: f.endswith(QUIET) or bool(DATA.match(f))
# a manager looked up by a name typed into the code: nobody's name is kept in this repo (the old keeper page had one, PAGES takes it out)
# (a guard for the plain ways of writing it; the private list of names, run over every commit before it is backed up, is the real one)
WHO = r"(?:display_?name|user_?name|owner_?name|team_?name)\b"
TYPED = re.compile(WHO + r"[^\n]{0,80}?(?:={2,3}|\b(?:includes|indexOf|startsWith|match)\()\s*(?:[\"'`]|/)[A-Za-z]"
                   r"|\[\s*[\"'`][A-Za-z][^\]\n]*\]\s*\.(?:includes|indexOf)\([^\n]{0,60}?" + WHO + r"|/\^?[A-Za-z][^/\n]{2,}/[a-z]*\.test\([^\n]{0,60}?" + WHO + r"|RegExp\(\s*[\"'`]\^?[A-Za-z][^\n]{0,80}?" + WHO + r"|switch\s*\([^\n)]{0,60}?" + WHO + r"[^\n]{0,20}\)\s*\{\s*case\s*[\"'`][A-Za-z]" + r"|[\"'`][A-Za-z][^\"'`\n]*[\"'`]\s*={2,3}\s*[^\n;]{0,40}?" + WHO, re.I)
HELD = re.compile(WHO + r"[^\n]{0,80}?(?:={2,3}|\b(?:includes|indexOf|startsWith)\()\s*([A-Za-z_$][\w$]*)", re.I)      # …or against a name kept in a constant of the same file


# …or by his number, or a league by its own: Sleeper's are 17 to 19 digits. The tests' made-up ones have six of one digit in a row, a real one never has so far (1 in 8,000 would)
NUMBER = re.compile(r"(?<![\d.])(?!\d*(\d)\1{5})\d{17,19}(?![\d.])")


def typed_in(s):
    return bool(TYPED.search(s)) or bool(NUMBER.search(s)) or any(re.search(r"\b(?:const|let|var)\s[^;\n]*?\b" + re.escape(v) + r"\s*=\s*[\"'`][A-Za-z]", s) for v in set(HELD.findall(s)))


LEFT = {
    "assets/js/config.js": (4, "68678f10"), "assets/js/engines/gameClock.js": (1, "db6e17f8"), "assets/js/engines/kdst.js": (2, "938bb5bf"), "assets/js/engines/vorp.js": (7, "07311365"), "report.html": (3, "6fb832d9"),
    "scripts/backtests/early_weeks/replay.py": (1, "a844bb12"), "scripts/backtests/faab_bids/score.py": (1, "dbeb82d8"), "scripts/backtests/scoring_extras/audit.mjs": (2, "98563549"),
    "scripts/backtests/season_replay/kdst.mjs": (2, "03a299cc"), "scripts/build_edges.mjs": (5, "46200f73"), "scripts/build_kdst.py": (10, "7a949e4e"), "scripts/build_redraft_data.py": (5, "3919088e"),
    "scripts/build_usage.py": (1, "30125a9d"), "scripts/preseason/build_preseason.py": (1, "10b761ac"), "scripts/preseason/history.py": (3, "ad009fae"), "scripts/proj/build_ros.py": (1, "62e16694"),
    "scripts/proj/build_sleeper_week.py": (1, "1429c319"), "scripts/proj/refresh_wx.py": (18, "2ed2fb39"), "scripts/report/build_report.py": (3, "413fa917"), "scripts/report/write_column.py": (4, "a40f7137"),
    "scripts/slim_stats.py": (3, "c6877cab"), "stats.html": (29, "4946b640"), "tests/engines/check_phase2.mjs": (1, "87ad4569"), "tests/preseason/test_editions.py": (3, "8092440d"),
    "tests/preseason/test_preseason.py": (2, "8c9476a7"), "tests/proj/test_refresh_wx.py": (14, "4b26c3fb"), "tests/proj/test_ros_build.py": (1, "55169b9e"), "tests/report/test_report_redraft.py": (6, "d5de0ad9"),
    "tests/site/check_audit_page.mjs": (1, "e11e8c12"), "tests/site/check_models.mjs": (13, "d9f07e12"), "tests/site/check_moments.mjs": (7, "06869b10"), "tests/site/check_weather.mjs": (7, "796dcba3"),
    "tests/site/moments.mjs": (18, "f5472ef9"), "tests/state/check_phase1.mjs": (6, "4d8c8fd8"),
}


def asks(out):
    """{file in the folder: the lines that name one}"""
    n = {}
    for f, (b, _) in out.items():
        if not f.startswith(BOX + "/") or quiet(f[len(BOX) + 1:]): continue
        L = [re.sub(r"\?v=\w+", "", x.strip()) for x in b.decode("utf-8", "replace").split("\n") if MENTION.search(x)]
        if L: n[f[len(BOX) + 1:]] = L
    return dict(sorted(n.items()))


def mentions(out):
    """{file in the folder: (how often it names one, a fingerprint of those lines)}"""
    return {f: (sum(len(MENTION.findall(x)) for x in L), hashlib.sha256("\n".join(sorted(L)).encode()).hexdigest()[:8]) for f, L in asks(out).items()}


def tree(repo, ref):
    out = subprocess.run(["git", "-C", repo, "archive", "--format=tar", ref], capture_output=True)
    if out.returncode: sys.exit(out.stderr.decode())
    with tarfile.open(fileobj=io.BytesIO(out.stdout)) as t:
        return {m.name: (t.extractfile(m).read(), m.mode & 0o777) for m in t if m.isfile()}


def edit(files, edits):
    for f, old, new, n in edits:
        if f not in files: raise SystemExit(f"{f}: not there")
        s = files[f][0].decode("utf-8"); rx = isinstance(old, re.Pattern); k = len(old.findall(s)) if rx else s.count(old)
        if k != n: raise SystemExit(f"{f}: {k} times instead of {n}: {(old.pattern if rx else old)[:90]}")
        files[f] = ((old.sub(lambda m: new, s) if rx else s.replace(old, new)).encode("utf-8"), files[f][1])


def build(files, own_data, left=False):
    """{path in this repo: (bytes, mode)} from {path in its repo: (bytes, mode)}"""
    files = dict(files)
    for f in DROP:
        if files.pop(f, None) is None: raise SystemExit(f"{f}: not there any more, take it off DROP")
    edit(files, FLOWS + WHERE + LOOK)
    for f, names in IMPORTS.items():      # after a first line of its own (#!, a comment), before the file's first import
        s = files[f][0].decode("utf-8"); m = re.search(r"^import ", s, re.M)
        if not m: raise SystemExit(f"{f}: no import to stand before")
        files[f] = ((s[:m.start()] + f"import {{ {names} }} from '{'../' * f.count('/')}where.mjs';\n" + s[m.start():]).encode("utf-8"), files[f][1])
    for f, src in (("where.mjs", "where.mjs"), ("assets/css/obsidian.css", "obsidian.css"), ("tests/site/check_look.mjs", "check_look.mjs")):
        if f in files: raise SystemExit(f"{f}: it has one of its own now")
        files[f] = (open(os.path.join(HERE, "scripts/onesite/add", src), "rb").read(), 0o644)
    if not own_data:
        edit(files, PAGES + SCRIPTS)
        for f in [x for x in files if SHARED.match(x)] + OURS:
            if files.pop(f, None) is None: raise SystemExit(f"{f}: not there any more, take it off OURS")
    out = {}
    for f, (name, sha) in JOBS.items():
        b, mode = files.pop(f".github/workflows/{f}", (b"", 0))
        if hashlib.sha256(b).hexdigest() != sha: raise SystemExit(f".github/workflows/{f} has changed there: bring it over to scripts/onesite/add/workflows/{name}, then put its new sha256 in JOBS")
        out[f".github/workflows/{name}"] = (open(os.path.join(HERE, "scripts/onesite/add/workflows", name), "rb").read(), 0o644)
    for f, (b, mode) in files.items():
        if f.startswith(".github/"): raise SystemExit(f"{f}: a new file there, no rule for it here")
        if f in NAME: b = MOVED_NOTE.encode() + b
        out[f"{BOX}/{NAME.get(f, f)}"] = (b, mode)
    if not own_data:
        here = mentions(out); none = (0, ""); pairs = [(f, here.get(f, none), LEFT.get(f, none)) for f in sorted({*here, *LEFT})]
        new = [f"{f}: {a[0]} instead of {b[0]}" if a[0] != b[0] else f"{f}: {a[0]} as before, in other words" for f, a, b in pairs if a != b]
        if new and not left: raise SystemExit(f"a shared file, or a script that stayed behind, is named other than LEFT says ({'; '.join(new)}): look at it, edit it if it reads one, then put it in LEFT (--left prints the list)")
        typed = [f for f, (b, _) in out.items() if f.startswith(BOX + "/") and not quiet(f[len(BOX) + 1:]) and typed_in(b.decode("utf-8", "replace"))]
        if typed: raise SystemExit(f"a manager is looked up by a name typed into {', '.join(typed)}, or a real league's or manager's number stands there: nobody's is kept here")
    return out


def write(root, out):
    """the folder made new: what an earlier run wrote and this one doesn't is taken away, by git's own list of files"""
    ls = subprocess.run(["git", "-C", root, "ls-files", "-z", "-c", "-o", "--exclude-standard", BOX, ".github/workflows"], capture_output=True, text=True).stdout.split("\0")
    gone = [f for f in ls if (f.startswith(BOX + "/") or f.startswith(".github/workflows/redraft-")) and f not in out]
    for f in gone: os.remove(os.path.join(root, f))
    for f, (b, mode) in out.items():
        p = os.path.join(root, f); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh: fh.write(b)
        os.chmod(p, mode)
    return gone


def main(a):
    own, left = "--own-data" in a, "--left" in a; a = [x for x in a if not x.startswith("--")]
    files = tree(a[0], a[1])
    if left:
        out = build(files, False, left=True); [print(f"{f}\n" + "\n".join("    " + x[:300] for x in L)) for f, L in asks(out).items()]; print("LEFT = {\n" + "\n".join(f'    "{f}": {n!r},' for f, n in mentions(out).items()) + "\n}"); return
    out = build(files, own); gone = write(HERE, out)
    # the page's own version stamps (?v=…) follow what was edited
    st = subprocess.run(["node", os.path.join(HERE, BOX, "scripts/stamp_versions.mjs")], capture_output=True, text=True)
    if st.returncode: raise SystemExit(st.stdout + st.stderr)
    print(f"{len(files)} files there, {len(out)} here, {len(DROP)} left behind, {len(gone)} of an earlier run taken away; data: {'its own copies' if own else 'ours for the shared files'}")


def selftest(repo, ref):
    files = tree(repo, ref); out = build(files, False); own = build(files, True); res = []

    def ok(what, good): res.append(bool(good)); print(f"{'PASS' if good else 'FAIL'} {what}")

    def stops(what, change, word):
        f = dict(files); change(f)
        try: build(f, False); ok(what + ": the run goes on", False)
        except SystemExit as e: ok(f"{what}: stops ({str(e)[:90]})", word in str(e))
    swap = lambda f, a, b: lambda d: d.__setitem__(f, (d[f][0].replace(a, b), d[f][1])) if a in d[f][0] else sys.exit(f"the self-test's own mark is gone from {f}")
    stops("a page asks for the lines another way", swap("stats.html", b"fetch('./data/lines.json'", b"fetch('./data/lines.json?x'"), "stats.html")
    stops("a page asks for them once more", lambda d: d.__setitem__("stats.html", (d["stats.html"][0] + b"fetch('./data/lines.json'", 0o644)), "2 times instead of 1")
    stops("a timed job has changed", swap(".github/workflows/week-refresh.yml", b"cron", b"cron "), "week-refresh.yml has changed there")
    stops("a new timed job", lambda d: d.__setitem__(".github/workflows/new.yml", (b"", 0o644)), "no rule for it here")
    stops("a timed job is gone", lambda d: d.pop(".github/workflows/build-data.yml"), "build-data.yml has changed there")
    stops("a script that was left behind is gone", lambda d: d.pop("scripts/proj/build_proj.py"), "take it off OURS")
    stops("a file to edit is gone", lambda d: d.pop("scripts/build_edges.mjs"), "not there")
    stops("a new page that asks for the projections", lambda d: d.__setitem__("assets/js/views/new.js", (b"fetch('./data/proj.json')", 0o644)), "assets/js/views/new.js: 1 instead of 0")
    stops("a new script that opens the lines", lambda d: d.__setitem__("scripts/new.py", (b'open(os.path.join(ROOT, "data/lines.json"))', 0o644)), "scripts/new.py: 1 instead of 0")
    more = lambda f, b: lambda d: d.__setitem__(f, (d.get(f, (b"", 0))[0] + b"\n" + b, 0o644))
    stops("a second shared address in the settings", more("assets/js/config.js", b"export const V = './data/venues.json';"), "assets/js/config.js: ")
    stops("last season asked for by a sum", more("assets/js/views/new.js", b"fetch(`data/stats/${state.season - 1}.json`)"), "assets/js/views/new.js: 1 instead of 0")
    stops("the same put together from its parts", more("scripts/new.py", b'open(os.path.join(ROOT, "data", "stats", f"{y - 1}.json"))'), "scripts/new.py: 1 instead of 0")
    for kind in ("cjs", "sh", "jsx", "yml"): stops(f"a new .{kind} file that reads the projections", more(f"scripts/new.{kind}", b"data/proj.json"), f"scripts/new.{kind}: 1 instead of 0")
    stops("a left-behind script brought in by importlib", more("scripts/new.py", b'importlib.import_module("mix")'), "scripts/new.py: 1 instead of 0")
    def swapped(d): f = "assets/js/engines/vorp.js"; b = d[f][0]; i = b.index(b"data/proj.json"); d[f] = (b[:i] + b"the projections" + b[i + 14:] + b"\nfetch('./data/proj.json');", 0o644)
    stops("one mention reworded away and a new ask put in", swapped, "as before, in other words")
    stops("another manager looked up by a typed-in name", more("legacy/keeper.html", b"const you = RAW.users.find(u => u.display_name === 'somebody');"), "a name typed into redraft/legacy/keeper.html")
    stops("the same with the name made small first", more("assets/js/views/new.js", b"users.find(u => (u.display_name || '').toLowerCase() === 'somebody')"), "a name typed into redraft/assets/js/views/new.js")
    # Fable's thirteen of check 34: an address put together in another way, and a name typed in another way
    for what, f, b in (("a helper and a bare file name", "assets/js/views/new.js", b"load('proj.json')"), ("a base in a constant", "assets/js/views/new.js", b"fetch(BASE + 'lines.json')"), ("a template with the folder in front", "assets/js/views/new.js", b"fetch(`${dir}/venues.json`)"),
                       ("parts joined", "scripts/new.py", b'os.path.join(ROOT, "data", "proj.json")'), ("parts with slashes", "scripts/new.py", b'(ROOT / "data" / "lines.json").read_text()'), ("seasons with slashes", "scripts/new.py", b'(ROOT / "data" / "stats" / f"{y}.json")'),
                       ("a script opened by its address", "scripts/new.py", b"spec_from_file_location('m', 'scripts/proj/mix.py')"), ("a script run as a module", "scripts/new.sh", b"python3 -m build_proj"), ("the same from a folder", "scripts/new.py", b'run([sys.executable, "-m", "scripts.proj.mix"])'),
                       ("an address in a settings file", "assets/settings.json", b'{"lines": "data/lines.json"}')):
        stops(f"{what} ({b.decode()})", more(f, b), f"{f}: 1 instead of 0")
    for what, b in (("in a list", b"users.find(u => ['somebody', 'else'].includes(u.display_name))"), ("as a pattern", b"users.find(u => /somebody/i.test(u.display_name || ''))"), ("in a constant", b"const ME = 'somebody';\nusers.find(u => u.display_name === ME)"), ("as a pattern from start to end", b"users.find(u => /^somebody$/i.test(u.display_name))"),
                    ("as a RegExp", b"users.find(u => new RegExp('somebody', 'i').test(u.display_name))"), ("in a switch", b"switch (u.display_name) { case 'somebody': mine = u; }"), ("as his number", b"users.find(u => u.user_id === '482915730264819573')")):
        stops(f"a manager's name {what}", more("assets/js/views/new.js", b), "a name typed into redraft/assets/js/views/new.js")
    goes = lambda b: build({**files, "assets/js/views/new.js": (b, 0o644)}, False)
    ok("an ask of this repo's own folder, and two names from Sleeper set side by side, go on", bool(goes(b"fetch('../data/proj.json'); const same = (a, b) => a.display_name === b.display_name;")))
    stops("a new test of a script that stayed behind", lambda d: d.__setitem__("tests/proj/test_new.py", (b"from mix import predict", 0o644)), "tests/proj/test_new.py: 1 instead of 0")
    stops("a finished season asked for in the folder", lambda d: d.__setitem__("assets/js/views/new.js", (b"fetch('data/stats/2024.json')", 0o644)), "assets/js/views/new.js: 1 instead of 0")
    ok("no manager's name is typed into the old keeper page", b"toLowerCase() === '" not in out[f"{BOX}/legacy/keeper.html"][0])
    ok(f"no shared file and no left-behind script comes along ({len(files)} there, {len(out)} here); with --own-data they do ({len(own)})", not any(SHARED.match(f[len(BOX) + 1:]) or f[len(BOX) + 1:] in OURS for f in out) and all(f"{BOX}/{f}" in own for f in OURS + ["data/proj.json"]))
    ok("nothing is written outside the folder but its workflow files", all(f.startswith((BOX + "/", ".github/workflows/redraft-")) for f in out))
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["git", "init", "-q", t], check=True); write(t, own); gone = write(t, out)
        here = {os.path.relpath(os.path.join(d, f), t).replace(os.sep, "/") for d, _, fs in os.walk(t) if ".git" not in d.split(os.sep) for f in fs}
        ok(f"a second run takes away what the first one left ({len(gone)} files) and leaves exactly its own; a third changes nothing", here == set(out) and set(gone) == set(own) - set(out) and not write(t, out))
    print(f"{sum(res)} of {len(res)} passed"); return 0 if all(res) else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest(*[x for x in sys.argv[1:] if not x.startswith("--")][:2]))
    main(sys.argv[1:])
