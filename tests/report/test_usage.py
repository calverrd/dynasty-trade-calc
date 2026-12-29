"""Movers -> Usage 2.0 Beta: the frozen forecast, the lists' rules and the record the page quotes (Dec 29 2026). Run: python3 tests/report/test_usage.py"""
import copy, json, os, re, shutil, subprocess, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "scripts/report")); import build_usage as bu, fit_usage as fu
fails = []
def ok(n, c, d=""): print(("ok   " if c else "FAIL ") + n + (f"  [{d}]" if d and not c else "")); c or fails.append(n)
M = json.load(open(os.path.join(ROOT, "scripts/report/usage_model.json"))); page = open(os.path.join(ROOT, "report.html"), encoding="utf-8").read()

# 1. the frozen numbers are what the code fits on 2013-2025
R = fu.rows(ROOT, fu.FIRST, fu.LAST); F = fu.fit(R)
ok("the frozen forecast is the code's own fit, 2013-2025", M["through"] == 2025 and M["first"] == 2013 and all(np.allclose(F[p]["w"] + F[p]["line"] + [F[p]["c"]], M["pos"][p]["w"] + M["pos"][p]["line"] + [M["pos"][p]["c"]], atol=1e-9) and F[p]["n"] == M["pos"][p]["n"] for p in F))
ok("no points scored among its inputs", not any(re.search(r"fp|pts|ppg", k) for v in M["inputs"].values() for k in v), M["inputs"])

# 2. the record the page quotes, worked out again season by season from earlier seasons only
rec, pts, none = ({k: [] for k in ("up", "down", "qb_up", "qb_down", "hurt")} for _ in range(3)); left = []
for y in range(2016, 2026):
    mm = dict(pos=fu.fit([r for r in R if r["y"] < y])); Y = bu.Season(ROOT, y)
    for W in fu.WEEKS:
        D = [r for r in R if r["y"] == y and r["W"] == W]; [bu.forecast(mm, r) for r in D]
        for k, l in bu.lists(D).items():
            for r in l:
                sg = 1 if k.endswith("up") else -1; none[k].append(r["nx"] is None); g = (Y.QB if r["pos"] == "QB" else Y.SK)[r["id"]]["rows"]
                if k == "hurt" and r["lw"] == W:   # he played this week and left early: did he play his team's next game?
                    nx = [w for w in sorted({q["w"] for rs in Y.team[r["tm"]].values() for q in rs}) if w > W]
                    if nx: left.append(nx[0] not in {q["w"] for q in g})
                if r["nx"] is not None: rec[k].append((r["nx"] - r["avg"]) * sg > 0); pts[k].append((np.mean([q["fp"] for q in Y.after(r, W)]) - np.mean([q["fp"] for q in g if q["w"] <= W])) * sg > 0)
base = lambda f: 100 * np.mean([r["nx"] > r["avg"] for r in R if r["y"] >= 2016 and r["nx"] is not None and f(r)]); al, qa = base(lambda r: r["pos"] != "QB" and r["floor"]), base(lambda r: r["pos"] == "QB")
P = lambda v: round(100 * float(np.mean(v))); got = dict(up=[P(rec["up"]), len(rec["up"])], down=[P(rec["down"]), len(rec["down"])], hurt=P(left), qb_up=P(rec["qb_up"]), qb_down=P(rec["qb_down"]), all=[round(al), round(100 - al)], qb_all=[round(qa), round(100 - qa)], pts=[P(pts["up"]), P(pts["down"])], none=[P(none["up"]), P(none["down"])])
u = re.search(r"const U_REC = (\{ up: .*?), snap:", page).group(1) + "}"; q = json.loads(re.sub(r"(\w+):", r'"\1":', u))
ok("the rates on the page are the lists' own record, and every player's beside them", q == got, f"page {q}, worked out {got}")

# 3. nothing from after the week: a season cut at Week 9 gives the same lists as the whole season
S = bu.Season(ROOT, 2025); C = copy.deepcopy(S)
for t in (C.SK, C.QB):
    for p in t.values(): p["rows"] = [r for r in p["rows"] if r["w"] <= 9]
C.team = {tm: {i: [r for r in rs if r["w"] <= 9] for i, rs in pl.items() if any(r["w"] <= 9 for r in rs)} for tm, pl in S.team.items()}
def edition(s):
    D = [bu.forecast(M, r) for r in s.players(9) + s.qbs(9)]; [r.__setitem__("inj", "") for r in D]; L = bu.lists(D)
    return {k: [(r["n"], round(r["exp"], 9), bu.why(s, D, r) if r["pos"] != "QB" else None) for r in l] for k, l in L.items()}, bu.teams(s, D, 9, None, False)
ok("later weeks change nothing in a Week 9 edition", edition(S) == edition(C)); later = edition(S)[0]["up"]; D9 = [bu.forecast(M, r) for r in S.players(10)]; ok("(and a later week's edition does differ)", [r["n"] for r in bu.lists(D9)["up"]] != [n for n, _, _ in later])

# 4. the rules, on every 2025 week
bad, seen = [], dict(up=0, down=0, hurt=0)
for W in range(5, 18):
    D = [bu.forecast(M, r) for r in S.players(W) + S.qbs(W)]; L = bu.lists(D)
    for k, sg in (("up", 1), ("down", -1)):
        seen[k] += len(L[k]); bad += [(W, k, r["n"]) for r in L[k] if not (max(r["u3"] * sg, r["u1"] * sg) >= 8 and r["pred"] * sg > 0 and r["floor"] and r["pos"] != "QB")]; bad += [(W, "order")] if [r["pred"] * sg for r in L[k]] != sorted([r["pred"] * sg for r in L[k]], reverse=True) else []
    seen["hurt"] += len(L["hurt"]); bad += [(W, "both", r["n"]) for r in L["down"] if r["low"]] + [(W, "size") for k in ("up", "down") if len(L[k]) > 15] + [(W, "qb") for k in ("qb_up", "qb_down") if len(L[k]) > 5 or any(r["pos"] != "QB" for r in L[k])]
ok("every listed player moved 8+ the way the forecast says; the short-snap ones are apart", not bad, bad[:5]); ok("each list has players in it", min(seen.values()) > 20, seen)

# 5. the weekly run on a copy of the site: a normal one, then with something wrong each time
def run(change=None, args=(), files=None, again=False):
    d = tempfile.mkdtemp(); raw = os.path.join(d, "raw"); os.makedirs(os.path.join(d, "data/stats")); os.makedirs(os.path.join(d, "scripts/report")); os.makedirs(raw)
    try:
        y = max(int(f[:4]) for f in os.listdir(f"{ROOT}/data/stats") if f[:4].isdigit()); st = json.load(open(f"{ROOT}/data/stats/{y}.json")); mo = copy.deepcopy(M); inj = {}
        if st.get("final") or int(st["weeks"]) < 8: y = 2025; st = json.load(open(f"{ROOT}/data/stats/2025.json")); st["final"], st["weeks"] = False, 15; mo["through"] = 2024
        if change: change(st, mo, inj)
        json.dump(st, open(f"{d}/data/stats/{y}.json", "w")); json.dump(mo, open(f"{d}/scripts/report/usage_model.json", "w")); json.dump(inj, open(f"{d}/depth.json", "w"))
        for n, b in (files or {}).items(): open(os.path.join(raw, n.format(y)), "wb").write(b)
        go = lambda: subprocess.run([sys.executable, f"{ROOT}/scripts/report/build_usage.py", raw, d, *args], capture_output=True, text=True); r = [go()]
        if again: f = f"{d}/data/reports/usage/" + os.listdir(f"{d}/data/reports/usage")[0]; e = json.load(open(f)); e["built"] = "2000-01-01T00:00Z"; json.dump(e, open(f, "w")); r.append(go())
        fs = os.listdir(f"{d}/data/reports/usage") if os.path.isdir(f"{d}/data/reports/usage") else []; return r[-1], (json.load(open(f"{d}/data/reports/usage/{fs[0]}")) if fs else None), st
    finally: shutil.rmtree(d, ignore_errors=True)
r, A, st = run(); ok("a normal run writes the edition", r.returncode == 0 and A and len(A["up"]) >= 5 and len(A["teams"]) >= 28, r.stderr[-300:]); ok("without play-by-play it still writes, with no first looks, end-zone or inside-10 columns", A and A["reads"] is False and not any("ez" in p or "fr" in p for t in A["teams"].values() for p in t["rec"]))
first = A["up"][0]; sl = next(p.get("sl") for p in st["players"].values() if p["n"] == first["n"] and p["pos"] == first["pos"])
fall = A["down"][0]; sf = next(p.get("sl") for p in st["players"].values() if p["n"] == fall["n"] and p["pos"] == fall["pos"]); names = lambda E, k: [x["n"] for x in E[k]]
r, B, _ = run(lambda s, m, i: i.update(inj={str(sl): ["Out", "Knee", ""], str(sf): ["IR", "Knee", ""]}))
ok("a riser Sleeper lists out isn't called a riser, and the next man moves up", B and first["n"] not in names(B, "up") and names(B, "up")[0] == names(A, "up")[1], names(B, "up")[:3] if B else r.stderr[-300:])
ok("a faller on IR is listed as hurt, not as losing his job", B and fall["n"] not in names(B, "down") and fall["n"] in names(B, "hurt") and next(x for x in B["hurt"] if x["n"] == fall["n"])["inj"] == "IR")
mt = next((x, o) for x in A["up"] + A["down"] for o in x["why"]["out"]); ms = next(p.get("sl") for p in st["players"].values() if p["n"] == mt[1] and p["pos"] in (("RB",) if mt[0]["pos"] == "RB" else ("WR", "TE")) and p.get("sl"))
r, B, _ = run(lambda s, m, i: i.update(inj={str(ms): ["IR", "Knee", ""]})); got = [x["why"]["out"] for k in ("up", "down") for x in B[k] if x["n"] == mt[0]["n"]] if B else r.stderr[-300:]; ok("a missing teammate carries his status of the day", bool(B) and got and f"{mt[1]} (IR)" in got[0] and not any("(" in o for x in A["up"] + A["down"] for o in x["why"]["out"]), got)
r, B, _ = run(lambda s, m, i: i.update(inj={str(sl): ["Questionable", "", ""]})); ok("a questionable riser stays, with his tag", B and names(B, "up")[0] == first["n"] and B["up"][0]["inj"] == "Questionable")
r, B, _ = run(lambda s, m, i: i.update(inj={str(sl): ["Out", "", ""]}), args=("--no-injuries",)); ok("an old edition built late leaves today's injuries out", B and names(B, "up")[0] == first["n"] and not any(x["inj"] for k in ("up", "down", "hurt") for x in B[k]))
ok("OUTISH matches the statuses that keep a man out, and not Questionable", all(bu.OUTISH.match(s) for s in ("IR", "PUP", "Out", "Doubtful", "Sus")) and not bu.OUTISH.match("Questionable") and not bu.OUTISH.match(""))
r, B, _ = run(lambda s, m, i: m.update(through=int(s["season"]))); ok("a forecast that has seen this season is refused, and nothing is written", r.returncode != 0 and B is None)
r, B, _ = run(lambda s, m, i: m["inputs"]["skill"].reverse()); ok("a forecast with other inputs is refused", r.returncode != 0 and B is None)
r, B, _ = run(lambda s, m, i: s.update(weeks=4)); ok("before Week 5: no list, no error", r.returncode == 0 and B is None, r.stderr[-200:])
r, B, _ = run(lambda s, m, i: s.update(final=True)); ok("a finished season: no list", r.returncode == 0 and B is None)
def drop(s, m, i): s["players"] = {k: v for n, (k, v) in enumerate(s["players"].items()) if n % 12 == 0}
r, B, _ = run(drop); ok("most players missing from the stats: nothing written", r.returncode != 0 and B is None, r.stdout[-200:])
r, B, _ = run(again=True); ok("a rerun with nothing new keeps the edition as it was", B and B["built"] == "2000-01-01T00:00Z", B and B["built"])
import gzip
H = "season_type,two_point_attempt,posteam,week,play_type,rusher_player_id,qb_kneel,qb_scramble,yardline_100,receiver_player_id,air_yards,game_id,play_id\n"; wk = int(st["weeks"]); pid = next(iter(k for k, p in st["players"].items() if p["pos"] == "WR" and any(x[0] == wk for x in p["rows"]))); tm = next(x[1] for x in st["players"][pid]["rows"] if x[0] == wk)
pb = gzip.compress((H + "".join(f"REG,0,{tm},{w},pass,,0,0,20,{pid},25,G{w},{n}\n" for w in (wk - 1, wk) for n in range(1, 11))).encode()); ft = lambda ws: ("nflverse_game_id,nflverse_play_id,read_thrown\n" + "".join(f"G{w},{n},1\n" for w in ws for n in range(1, 11))).encode()
r, B, _ = run(files={"play_by_play_{}.csv.gz": pb, "ftn_charting_{}.csv": ft((wk - 1, wk))}); ok("with every target charted, first looks are shown", B and B["reads"] is True, r.stdout + r.stderr[-300:]); w = next((p for p in B["teams"][tm]["rec"] if p["n"] == st["players"][pid]["n"]), None) if B else None; ok("(and counted: all of the team's went to him)", w is None or w["fr"][2] == 100 and w["ez"][2] == 10, w)
r, B, _ = run(files={"play_by_play_{}.csv.gz": pb, "ftn_charting_{}.csv": ft((wk - 1,))}); ok("the newest week not charted yet: first looks are left out, the rest is written", B and B["reads"] is False and not any("fr" in p for t in B["teams"].values() for p in t["rec"]), r.stderr[-300:])
print(f"\n## usage 2.0: {'all passed' if not fails else f'{len(fails)} failed'}"); sys.exit(1 if fails else 0)
