"""The Weekly Report column's starter-odds line, from the writer to the page (Dec 21 2026). Run: python3 tests/report/test_odds_line.py
On Dec 20 the writer's wording changed and the page's pattern didn't, so the odds chip would have dropped out of the New look; and
from recap Week 14 "Next five weeks" ran past the end of the season. The real writer runs on the newest edition with its recap week
changed, and report.html's own patterns read the result."""
import json, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); fails = []
def ok(n, c, d=""): print(("ok   " if c else "FAIL ") + n + (f"  [{d}]" if d and not c else "")); c or fails.append(n)
src = open(os.path.join(ROOT, "report.html"), encoding="utf-8").read()
js = lambda s: re.compile(s)   # these two patterns are the same in Python
CHIP = js(re.search(r"const nFive = t => \(t\.p \|\| \[\]\)\.map\(x => /(.+?)/\.exec", src).group(1)); BOIL = js(re.search(r"const N_BOIL = /(.+)/;", src).group(1))
ed = json.load(open(os.path.join(ROOT, "data/reports/index.json")))["editions"][0]["file"]
def column(recap):
    d = tempfile.mkdtemp()
    try:
        for n in ("stats", "depth-chart.json"): os.path.exists(f"{ROOT}/data/{n}") and (os.makedirs(f"{d}/data", exist_ok=True), os.symlink(f"{ROOT}/data/{n}", f"{d}/data/{n}"))
        for n in ("depth.json", "ktc.json"): os.path.exists(f"{ROOT}/{n}") and os.symlink(f"{ROOT}/{n}", f"{d}/{n}")
        os.makedirs(f"{d}/data/reports"); E = json.load(open(f"{ROOT}/data/reports/{ed}")); E["recap"], E["week"] = recap, recap + 1
        json.dump(E, open(f"{d}/data/reports/{ed}", "w")); json.dump({"editions": [{"file": ed}]}, open(f"{d}/data/reports/index.json", "w"))
        r = subprocess.run([sys.executable, f"{ROOT}/scripts/report/write_column.py", d, "--out", f"{d}/a.json"], capture_output=True, text=True)
        if not os.path.exists(f"{d}/a.json"): return None, r.stdout + r.stderr
        return [x for t in json.load(open(f"{d}/a.json"))["takeaways"] for x in t["p"]], ""
    finally: shutil.rmtree(d, ignore_errors=True)
for recap, want in ((11, "Next five weeks"), (13, "Next five weeks"), (14, "Weeks 15–18"), (15, "Weeks 16–18"), (16, None), (17, None)):
    ps, err = column(recap); lines = [p for p in ps or [] if "chance he scores like" in p]
    ok(f"recap Week {recap}: the column is written", ps is not None, err[-300:])
    if want is None: ok(f"recap Week {recap}: no odds with {18 - recap} weeks left", ps is not None and not lines, lines); continue
    ok(f"recap Week {recap}: every odds line says {want}", len(lines) >= 1 and all(l.startswith(want + ", if he plays") for l in lines), lines)
    m = [CHIP.search(l) for l in lines]
    ok(f"recap Week {recap}: the page's chip reads it, and it folds away as context", all(x and x.group(1) == want and x.group(2).isdigit() for x in m) and all(BOIL.search(l) for l in lines), lines)
old = "Next five weeks: about an 85% chance he scores like a top-24 WR."; m = CHIP.search(old)
ok("the older editions' wording still reads", bool(m) and m.group(2) == "85" and m.group(3) == "top-24 WR" and bool(BOIL.search(old)))
ok("an ordinary sentence isn't taken for odds", not CHIP.search("Weeks 16–18 look rough for him.") and not BOIL.search("Weeks 16–18 look rough for him."))
print(f"\n## odds line: {'all passed' if not fails else f'{len(fails)} failed'}"); sys.exit(1 if fails else 0)
