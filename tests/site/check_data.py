"""Data checks for the automated site checks (.github/workflows/site-checks.yml).
FAIL: a JSON file in data/ (or ktc.json) that doesn't parse; pick-odds rows that don't add to 100 or have the hit share
above starter-or-better; Year 2-3 odds outside 0-100 or a hit odds above the starter odds; the current season's stats
file missing. NOTE: Sleeper's "Player Invalid" placeholder still in the trade-log names (the crawler rewrites it).
Usage: python3 tests/site/check_data.py [repo root]"""
import json, os, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
fails, notes, passes = [], [], []


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


# 1. every JSON file parses
bad = []; n = 0
for base in ("data",):
    for dp, _, fs in os.walk(os.path.join(ROOT, base)):
        for fn in fs:
            if fn.endswith(".json"):
                n += 1
                try:
                    load(os.path.relpath(os.path.join(dp, fn), ROOT))
                except Exception as e:  # noqa: BLE001
                    bad.append(f"{os.path.relpath(os.path.join(dp, fn), ROOT)}: {str(e)[:120]}")
try:
    load("ktc.json"); n += 1
except Exception as e:  # noqa: BLE001
    bad.append(f"ktc.json: {str(e)[:120]}")
(fails.append(("JSON files", "; ".join(bad[:5]))) if bad else passes.append(f"all {n} JSON files parse"))

# 2. pick odds: [lo, hi, hit, starter only, bust] rows add to 100
try:
    po = load("data/pick-odds.json"); badr = []
    for k in ("sf", "oneQb"):
        if not po.get(k):
            badr.append(f"{k} table missing or empty")   # (Gemini) an empty table can't pass silently
        for r in po.get(k) or []:
            lo, hi, h, s, b = r[:5]
            if abs(h + s + b - 100) > 1 or lo > hi or min(h, s, b) < 0:
                badr.append(f"{k} {r}")
    (fails.append(("pick odds rows", "; ".join(badr[:4]))) if badr else passes.append("pick-odds rows add to 100"))
except Exception as e:  # noqa: BLE001
    fails.append(("pick odds", str(e)[:160]))

# 3. Year 2-3 odds: 0-100, hit odds not above starter odds
try:
    y2 = load("data/rookie-y2.json"); badr = []; cnt = 0
    for pos, d in (y2.get("pos") or {}).items():
        for r in d.get("players") or []:
            a, b = r.get("now"), r.get("now12")
            if a is None:
                continue
            cnt += 1
            if not 0 <= a <= 100 or (b is not None and (not 0 <= b <= 100 or a > b + 0.05)):
                badr.append(f"{pos} {r.get('n')} {a} / {b}")
    (fails.append(("Year 2-3 odds", "; ".join(badr[:4]))) if badr else passes.append(f"Year 2-3 odds in range, hit at or under starter ({cnt} players)"))
except Exception as e:  # noqa: BLE001
    fails.append(("Year 2-3 odds", str(e)[:160]))

# 4. the current season's stats file exists
try:
    cur = load("data/stats/index.json").get("current")
    (passes.append(f"stats file for {cur} present") if os.path.exists(os.path.join(ROOT, f"data/stats/{cur}.json")) else fails.append(("stats", f"data/stats/{cur}.json missing")))
except Exception as e:  # noqa: BLE001
    fails.append(("stats index", str(e)[:160]))

# 5. note: Sleeper's placeholder name
try:
    nm = load("data/trades/names.json")
    inv = [k for k, v in nm.items() if v and str(v[0]).strip().lower() == "player invalid"]
    if inv:
        notes.append(("trade-log names", f"{len(inv)} 'Player Invalid' entries (the page shows them as Unknown player; the crawler rewrites them on its next run)"))
except Exception:  # noqa: BLE001
    pass

md = [f"## Data checks: {f'{len(fails)} failed' if fails else 'all passed'}", ""]
if fails:
    md += ["### Failed"] + [f"- **{a}**: {b}" for a, b in fails] + [""]
md += ["### Passed"] + [f"- {p}" for p in passes] + [""]
if notes:
    md += ["### Notes (not failures)"] + [f"- {a}: {b}" for a, b in notes]
out = "\n".join(md)
print(out)
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
        f.write(out + "\n")
sys.exit(1 if fails else 0)
