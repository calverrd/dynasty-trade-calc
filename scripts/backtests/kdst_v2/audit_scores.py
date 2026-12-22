"""Accuracy audit (Dec 22 2026): are the K and D/ST points the site works from the points Sleeper pays out?
Every team-game Sleeper has a box score for, 2018-2026 (2026 through Week 15). Two versions of our rows: BEFORE = data/stats as committed at 4e4c55c (git show), AFTER = the
fixed builder (rows.py). Kickers against Sleeper's pts_std (its default scoring is the standard scoring used here). Defenses against Sleeper's own stat line put through the
same standard scoring: Sleeper's DEF pts_std used another default before 2026 (its own stat lines reproduce it in 100% of 2026 team-games but 68-76% of 2018-2025 ones).
usage: RAW_DIR=... LAB_DIR=... python3 audit_scores.py [out file]"""
import glob, gzip, importlib.util, json, os, subprocess, sys
import numpy as np, pandas as pd
RAW, LAB = os.environ["RAW_DIR"], os.environ["LAB_DIR"]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", ".."); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "audit_scores.txt")
BASE = "4e4c55c"; os.makedirs(os.path.dirname(OUT), exist_ok=True); L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))
sys.argv = ["x", "/tmp/none", os.path.join(ROOT, "data")]; sp = importlib.util.spec_from_file_location("KL", os.path.join(ROOT, "scripts", "proj", "kdst_log.py")); KL = importlib.util.module_from_spec(sp); sp.loader.exec_module(KL)
S = [dict(season=int(os.path.basename(f)[:4]), week=int(os.path.basename(f)[5:7]), pos=(x.get("player") or {}).get("position"), team=KL.tk(x.get("team")), **(x.get("stats") or {}))
     for f in sorted(glob.glob(f"{RAW}/sleeper_stats/*.json.gz")) for x in json.load(gzip.open(f))]
S = pd.DataFrame(S); n = lambda d, c: pd.to_numeric(d[c], errors="coerce").fillna(0) if c in d else pd.Series(0.0, index=d.index)
SK = S[S.pos == "K"].assign(v=lambda d: n(d, "pts_std")).groupby(["season", "team", "week"]).v.sum()
MAP = {"sack": "sack", "int": "int", "fr": "fum_rec", "ff": "ff", "dtd": "def_td", "sfty": "safe", "blk": "blk_kick", "d2pt": "def_2pt", "sttd": "def_st_td", "stfr": "def_st_fum_rec", "stff": "def_st_ff", "pa": "pts_allow"}
SD = S[S.pos == "DEF"].drop_duplicates(["season", "team", "week"]).set_index(["season", "team", "week"]); SD = pd.DataFrame({a: n(SD, b) for a, b in MAP.items()})
new = pd.read_pickle(f"{LAB}/kd/rows.pkl")
def before(y):
    d = json.loads(subprocess.run(["git", "show", f"{BASE}:data/stats/{y}.json"], cwd=ROOT, capture_output=True, check=True).stdout)
    return pd.DataFrame(d["k"], columns=d["k_cols"]), pd.DataFrame(d["def"]["rows"], columns=d["def"]["cols"])
say(f"# K and D/ST points against Sleeper's box scores (audit_scores.py); before = data/stats at {BASE}, after = the fixed builder\n")
say("season   K games   same points before -> after   |   D/ST games   same points before -> after   same points allowed before -> after"); T = []
for y in range(2018, 2027):
    kb, db = before(y); ka, da = (new[z][new[z].season == y] for z in "kd"); r = {}
    for lab, k, d in (("b", kb, db), ("a", ka, da)):
        q = [(KL.k_points(x), SK.get((y, KL.tk(x["tm"]), int(x["w"])))) for x in k.to_dict("records")]; q = [(a, b) for a, b in q if b is not None]; r["k" + lab] = [abs(a - b) < .01 for a, b in q]
        o = [(x, SD.loc[(y, KL.tk(x["tm"]), int(x["w"]))].to_dict()) for x in d.to_dict("records") if (y, KL.tk(x["tm"]), int(x["w"])) in SD.index]
        r["d" + lab] = [abs(KL.def_points(x) - KL.def_points({**x, **s})) < .01 for x, s in o]; r["p" + lab] = [x["pa"] == s["pa"] for x, s in o]
    m = lambda z: 100 * float(np.mean(r[z])); T.append((y, r)); say(f"{y}     {len(r['ka']):5d}     {m('kb'):5.1f}% -> {m('ka'):5.1f}%              |   {len(r['da']):5d}        {m('db'):5.1f}% -> {m('da'):5.1f}%              {m('pb'):5.1f}% -> {m('pa'):5.1f}%")
for lab, ys in (("2018-2026", range(2018, 2027)), ("2021-2026", range(2021, 2027))):
    g = lambda z: 100 * float(np.mean(sum((r[z] for y, r in T if y in ys), []))); say(f"{lab}: K {g('kb'):.1f}% -> {g('ka'):.1f}%, D/ST points {g('db'):.1f}% -> {g('da'):.1f}%, points allowed {g('pb'):.2f}% -> {g('pa'):.2f}%  ({sum(len(r['da']) for y, r in T if y in ys)} D/ST team-games)")
open(OUT, "w").write("\n".join(L) + "\n")
