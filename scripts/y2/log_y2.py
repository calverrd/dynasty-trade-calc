#!/usr/bin/env python3
"""Weekly Year 2 / prospect odds + market log (O6): validation data for the planned buy / sell reads (O1-O3).

Point-in-time market prices can't be rebuilt later (ktc.json and data/fc/ are overwritten every day), so each run keeps
a dated snapshot of every young WR / RB / TE / QB (this season's rookies, the two classes before them, and the next
draft class) with what the models said that day and what the market paid.

Per player: name, pos, draft year, pick, prospect-model tier + odds (data/predraft-*.json), Year 2 hit odds, 12+ odds,
projected PPG, games / team games (data/rookie-y2.json), KTC superflex + 1QB (ktc.json), FantasyCalc superflex PPR
(data/fc/fc-sf-ppr1-none.json). With model-facts.js on 2.0 the odds are 2.0's (data/two/), as the site shows them, and the file says so (set: two).

Writes data/y2-log/YYYY-MM-DD.json (UTC date; a rerun the same day overwrites). Separate from data/signal-log (that one
stays untouched for the Jan 11 audit). Never fails the workflow.
Usage: python3 scripts/y2/log_y2.py [repo root]
"""
import datetime, json, os, re, sys, unicodedata

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import model_facts   # noqa: E402  (which files the site's odds come from: model-facts.js "use")

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
POS_FILES = {"WR": "wr", "RB": "rb", "TE": "te", "QB": "qb"}
# (Dec 14, Gemini's Rookies audit) the hub's alias pairs (index.html NAME_ALIASES), as scripts/log_signals.py has them;
# tests/site/check_ktc_names.mjs checks this copy too. The old three pairs missed Matt Hibner (fc_sf logged null)
ALIAS_PAIRS = [("hollywood brown", "marquise brown"), ("chig okonkwo", "chigoziem okonkwo"), ("cameron ward", "cam ward"),
               ("joshua palmer", "josh palmer"), ("gabe davis", "gabriel davis"), ("mitchell trubisky", "mitch trubisky"),
               ("nathaniel dell", "tank dell"), ("ken walker", "kenneth walker"), ("joshua dobbs", "josh dobbs"),
               ("jeffery wilson", "jeff wilson"), ("scotty miller", "scott miller"), ("olabisi johnson", "bisi johnson"),
               ("kenny gainwell", "kenneth gainwell"), ("matt hibner", "matthew hibner"),
               ("kc concepcion", "kevin concepcion"), ("jam miller", "jamarion miller"),
               ("zonovan knight", "bam knight")]
SPELLINGS = {}
for _a, _b in ALIAS_PAIRS:
    SPELLINGS.setdefault(_a, []).append(_b)
    SPELLINGS.setdefault(_b, []).append(_a)


def key(name):   # letters only, suffixes dropped (same key as scripts/log_signals.py)
    s = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z]", "", s)


def keys(name):
    s = re.sub(r"\s+", " ", re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower())).strip()
    return [key(name)] + [key(o) for o in SPELLINGS.get(s, [])]


def load(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return json.load(f)


def main():
    facts = model_facts.load(os.path.join(ROOT, "model-facts.js")); y2 = load(model_facts.file("rookie", F=facts))      # the odds the site shows (model-facts.js "use")
    season = int(y2["season"])
    ktc = load("ktc.json")
    fc = load("data/fc/fc-sf-ppr1-none.json")
    K = {}
    for p in ktc.get("players", []):
        K[f"{p.get('position')}|{key(p.get('playerName'))}"] = ((p.get("superflexValues") or {}).get("value"), (p.get("oneQBValues") or {}).get("value"))
    ci = {f: i for i, f in enumerate(fc.get("fields", []))}
    F = {f"{r[ci['pos']]}|{key(r[ci['name']])}": r[ci["val"]] for r in fc.get("players", [])}
    Y = {}
    for pos, P in (y2.get("pos") or {}).items():
        for r in P["players"]:
            Y[(pos, r["yr"], key(r["n"]))] = r
    # RB depth-chart slot today (depth.json, Sleeper order): saved so "listed RB3 or lower" can be graded on later classes
    RBD = {}
    try:
        for team, lst in (load("depth.json").get("teams") or {}).items():
            for r in lst:
                RBD[key(r.get("n"))] = r.get("o")
    except Exception:
        RBD = {}
    rows = []
    for pos, f in POS_FILES.items():
        d = load(model_facts.file("prospect", f, facts))
        fl = d["fields"]
        for a in d["rows"]:
            o = dict(zip(fl, a))
            yr = o["yr"]
            if not (season - 2 <= yr <= season + 1):
                continue
            yy = next((Y[(pos, yr, k)] for k in keys(o["n"]) if (pos, yr, k) in Y), None)   # (Dec 14) the Year 2-3 file's spelling too
            mk = next((K[f"{pos}|{k}"] for k in keys(o["n"]) if f"{pos}|{k}" in K), (None, None))
            fv = next((F[f"{pos}|{k}"] for k in keys(o["n"]) if f"{pos}|{k}" in F), None)
            rows.append({"name": o["n"], "pos": pos, "draft_yr": yr, "pick": o.get("pk"), "board": o.get("bd"),
                         "pd_tier": o.get("tier"), "pd_odds": o.get("p14") if pos == "WR" else o.get("ph"),
                         "y2_hit": yy and yy.get("now"), "y2_live": yy and yy.get("s2"), "y2_live_stage": yy and yy.get("s2_stage"), "rb_depth": RBD.get(key(o["n"])) if pos == "RB" else None, "y2_12": yy and yy.get("now12"), "y2_proj": yy and yy.get("proj"),
                         "gp": yy and yy.get("gp"), "team_games": yy and yy.get("k"), "rookie_ppg": yy and yy.get("ppg"),
                         "ktc_sf": mk[0], "ktc_1qb": mk[1], "fc_sf": fv})
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    out = {"date": today, "log_schema": 1, "season": season, "through_week": y2.get("through"),
           "marks": {pos: (y2["pos"][pos]["mark"] if pos in y2.get("pos", {}) else None) for pos in POS_FILES}, **({"set": "two", "rookie_marks": {pos: facts["two"]["rookie"][pos]["hit"] for pos in POS_FILES}} if y2.get("two") else {}),
           "sources": {"y2_built": y2.get("built"), "ktc_updated": ktc.get("updatedAt"), "fc_updated": fc.get("updated")},
           "count": len(rows), "players": sorted(rows, key=lambda r: (r["pos"], -r["draft_yr"], -(r["ktc_sf"] or 0)))}
    os.makedirs(os.path.join(ROOT, "data/y2-log"), exist_ok=True)
    path = os.path.join(ROOT, "data/y2-log", f"{today}.json")
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"), allow_nan=False)
    nomkt = sum(1 for r in rows if r["ktc_sf"] is None and r["fc_sf"] is None and r["pick"])
    print(f"Wrote {path}: {len(rows)} players ({nomkt} drafted with no market value), season {season} through Week {out['through_week']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001  the log must never fail the workflow
        print(f"y2 log skipped: {e}")
