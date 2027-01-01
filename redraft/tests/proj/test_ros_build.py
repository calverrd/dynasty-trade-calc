"""Offline tests: ros_blend.py, build_ros.py's mid-week clock and consensus loading, build_sleeper_week.py."""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "scripts/proj"))
import build_ros as B  # noqa: E402
import build_sleeper_week as S  # noqa: E402
import ros_blend as RB  # noqa: E402

n = bad = 0


def ok(c, what):
    global n, bad
    n += 1
    if not c:
        bad += 1
        print("FAILED:", what)


# ---- the arithmetic and the shipped weights
C = json.load(open(os.path.join(ROOT, "scripts/proj/ros_coefficients.json")))["consensus"]
ok(set(C) == {"late", "early", "none"} and all(set(C[m]) == {"QB", "RB", "WR", "TE"} for m in C), "weights for each information set and position")
for m in C:
    for p, w in C[m].items():
        A, G = RB.features([.9, .5], [15, 8], [3, np.nan], ["", "IR"], [5, 5], m != "none")
        ok(len(w["avail"]) == A.shape[1] + 1 and len(w["pg"]) == G.shape[1] + 1, f"{m} {p}: a weight for every feature")
        one = lambda **k: RB.apply(w, [k.get("a", .8)], [k.get("g", 15)], [k.get("e", 10)], [k.get("t", "")], [k.get("l", 5)], m != "none")
        # (a QB's IR and Out weights are about equal, so only the order against a healthy player is checked)
        ok(max(one(t="IR")[0][0], one(t="Out")[0][0]) < one()[0][0] - (.03 if m == "early" else .1), f"{m} {p}: a player on IR or Out plays less than a healthy one")
        ok(one(a=.9)[0][0] >= one(a=.5)[0][0] and one(g=18)[1][0] * 18 >= one(g=9)[1][0] * 9, f"{m} {p}: a better model projection never lowers the result")
        if m != "none":
            tot = [one(e=e)[0][0] * one(e=e)[1][0] for e in (2, 8, 20, 40)]
            ok(tot == sorted(tot, reverse=True), f"{m} {p}: a better consensus rank gives more points")
# the weights after Weeks 1 to 3 (J124, scripts/backtests/early_weeks/weights.py): his August place, or the experts' place once their list is in
E = json.load(open(os.path.join(ROOT, "scripts/proj/ros_coefficients.json")))["early_weeks"]
POS = {"QB", "RB", "WR", "TE"}
ok(E["cuts"] == [1, 2, 3] and E["train_from"] == 2011 and all(set(E[m]) == POS for m in ("august", "ranks", "avail_stack", "stat_stack", "range_ratio_10_90")), "early: every weight for every position")
ok(all(set(E["stat_stack"][p]) == set(B.STATS) and all(len(v) == 3 for v in E["stat_stack"][p].values()) and len(E["avail_stack"][p]) == 3 for p in POS), "early: every stat has its three numbers")
ok(all(set(E["range_ratio_10_90"][p]) == {"1", "2", "3"} and all(0 < a < 1 < b for a, b in E["range_ratio_10_90"][p].values()) for p in POS), "early: a range for each week")
for m in ("august", "ranks"):
    for p, w in E[m].items():
        one = lambda **k: RB.apply(w, [k.get("a", .8)], [k.get("g", 15)], [k.get("e", 10)], [k.get("t", "")], [k.get("l", 15)], True)
        tot = [one(e=e)[0][0] * one(e=e)[1][0] for e in (2, 8, 20, 40)]
        ok(tot == sorted(tot, reverse=True) and tot[0] > tot[-1], f"early {m} {p}: a better place gives more points")
        ok(max(one(t="IR")[0][0], one(t="Out")[0][0]) < one()[0][0] and one(g=18)[1][0] * 18 > one(g=9)[1][0] * 9, f"early {m} {p}: IR and Out play less, a better model projection counts for more")
ok([B.standing(t) for t in ("IR", "PUP", "NFI", "Out", "Doubtful", "Questionable", "Sus", "")] == ["IR", "PUP", "NFI", "", "", "", "", ""], "early: before the tags turn over only the long-absence lists count")

ok(RB.flags("Questionable") == (0, 0, 1) and RB.flags("PUP") == (1, 0, 0) and RB.flags("Doubtful") == (0, 1, 0) and RB.flags(None) == (0, 0, 0), "injury tags")

# ---- the same data gives the same model, past scikit-learn's 10,000-row switch to a random holdout
from sklearn.ensemble import HistGradientBoostingRegressor  # noqa: E402
rng = np.random.default_rng(0)
Xr = rng.normal(size=(10500, 4))
yr = Xr[:, 0] + rng.normal(size=10500)
two = [HistGradientBoostingRegressor(max_iter=20, **B.L.HGB).fit(Xr, yr).predict(Xr[:200]) for _ in range(2)]
ok(np.array_equal(*two), "two fits on over 10,000 rows are identical")
lab = open(os.path.join(ROOT, "scripts/backtests/ros_lab/ros_lab.py")).read()
ok(lab.count("HistGradientBoostingRegressor(") == lab.count("**HGB)") == 2, "every boosting model in the lab uses those settings")

# ---- mid-week: Thursday's teams have played Week 15, the others haven't (or are on a bye)
reg = pd.DataFrame([(14, "2026-12-13", "KC", "NE", 20), (14, "2026-12-13", "SF", "LAC", 20), (15, "2026-12-17", "SF", "LAC", 24),
                    (15, "2026-12-21", "KC", "NE", np.nan), (13, "2026-12-06", "DAL", "NYG", 10), (16, "2026-12-27", "DAL", "NYG", np.nan)],
                   columns=["week", "gameday", "home_team", "away_team", "home_score"])
c = B.team_clock(reg, 15)
ok(c["SF"] == {"games": 2, "last": 15, "day": "2026-12-17", "k": 15}, "a team that has played this week is through it")
ok(c["KC"]["games"] == 1 and c["KC"]["last"] == 14 and c["KC"]["k"] == 14, "a team still to play this week is not a game behind")
ok(c["DAL"]["k"] == 15 and c["DAL"]["last"] == 13, "a team on a bye is through the week")

ok(B.weeks_done(reg, 15) == 14 and B.weeks_done(reg, 12) == 0 and B.weeks_done(reg[reg.week == 15], 15) == 0, "the last finished week: a week with a game to play isn't, and Week 1 mid-week is none")

ok([str(B.tags_fresh_from(x).date()) for x in ("2026-12-17", "2026-12-20", "2026-12-21", "2026-12-23")] == ["2026-12-24"] * 3 + ["2026-12-31"],
   "injury tags turn over on the Thursday after the week's games, for every team")
r0 = B.ROOT
B.ROOT = tempfile.mkdtemp()
os.makedirs(f"{B.ROOT}/data")
def tag_files(chart="2026-12-24T17:00:00Z", depth="2026-12-24T17:00:00Z"):
    json.dump({"updatedAt": chart, "teams": {"KC": [["1", "A", "WR", 1, "Questionable", "g"], ["2", "B", "WR", 2, "", "g"]]}}, open(f"{B.ROOT}/data/depth-chart.json", "w"))
    json.dump({"updatedAt": depth, "inj": {"3": ["Out", "", ""]}, "out": {"3": "IR", "4": "IR"}}, open(f"{B.ROOT}/data/depth.json", "w"))
tag_files()
day = lambda x: pd.Timestamp(x)
ok(B.load_tags("2026-12-24") == ({"1": "Questionable", "3": "Out", "4": "IR"}, day("2026-12-24")), "injury tags from the depth chart, inj, then out, and their day")
tag_files(depth="2026-12-22T17:00:00Z")
ok(B.load_tags("2026-12-24")[1] == day("2026-12-22"), "the day is the older file's: a download that failed leaves yesterday's tags")
ok(B.load_tags("2026-12-20")[1] == day("2026-12-20"), "never later than today (a replay)")
tag_files(depth=None)
ok(B.load_tags("2026-12-24")[1] is None, "a file without a date: the day isn't known")
tag_files()

# ---- which numbers, and what they go by (Fable, Dec 31: nothing held main's early part)
ok([B.season_part(*x) for x in ((1, 0), (1, 1), (2, 1), (3, 3), (4, 3), (4, 4), (17, 17), (18, 17))] == ["off", "early", "early", "early", "full", "full", "full", "off"],
   "no numbers before Week 1 is over, Weeks 1 to 3 on their own weights, the usual ones from Week 4's first stats, none after the season")
clock = {"KC": {"day": "2027-09-12"}, "SF": {"day": "2027-09-16"}}      # KC played on Sunday, SF on the Thursday after
kn = lambda ecr, tags, early, ranks=True: B.information(["KC", "SF", "XX"], clock, {("WR", "1"): 1.0} if ranks else {}, ecr and day(ecr), tags and day(tags), early)
ok(kn("2027-09-10", "2027-09-14", True) == (["august"] * 3, [False] * 3), "early: on Tuesday his August place, and the tags are last week's")
ok(kn("2027-09-17", "2027-09-17", True) == (["ranks", "august", "august"], [True, False, False]), "early: on Friday the experts' place and this week's tags; a Thursday team still waits; a team not on the clock has neither")
ok(kn("2027-09-10", "2027-09-17", True) == (["august"] * 3, [True, False, False]), "early: the tags have turned over and the experts' list hasn't: August, with this week's tags")
ok(kn("2027-09-17", "2027-09-14", True)[0] == ["august"] * 3, "early: a new list with old tags (a download that failed): August")
ok(kn("2027-09-17", None, True) == (["august"] * 3, [False] * 3), "early: tags without a date are old")
ok(kn("2027-09-17", "2027-09-17", False)[0] == ["late", "early", "early"] and kn("2027-09-10", "2027-09-17", False)[0] == ["early"] * 3 and kn(None, "2027-09-17", False, False)[0] == ["none"] * 3, "from Week 4 on: late, early and none")
sg = B.early_signs(["WR"] * 4, ["1", "2", "3", "9"], ["ranks", "august", "august", "ranks"], ["Out", "Out", "IR", ""], [True, False, False, True], {("WR", "1"): 5.0, ("WR", "2"): 6.0}, {("WR", "1"): 50, ("WR", "2"): 60, ("WR", "3"): 70, ("WR", "9"): 90})
ok(sg[0] == ["Out", "", "IR", ""] and sg[1][:3] == [5.0, 60, 70] and np.isnan(sg[1][3]), "early: an old Out is dropped and IR kept; the experts' place with their set, the August one with its own, never one for the other")
ok(kn("2027-09-17", "2027-09-16", True)[1] == [True, False, False], "the Thursday the tags turn over counts already")
# all of it together, from the files: on Friday the tag files are still Tuesday's (a download that failed), then Friday's
pl = pd.DataFrame({"team": ["KC", "KC", "SF"], "position": ["WR"] * 3, "sid": ["1", "4", "3"]}); rk, au = {("WR", "1"): 5.0, ("WR", "4"): 6.0, ("WR", "3"): 7.0}, {("WR", "1"): 50, ("WR", "4"): 60, ("WR", "3"): 70}
sg_ = lambda today, early=True: (lambda q: (list(q["set"]), list(q.tag), list(q.ecr)))(B.signs_today(pl, clock, rk, day("2027-09-17"), today, early, au))
tag_files("2027-09-14T17:00:00Z", "2027-09-14T17:00:00Z")
ok(sg_("2027-09-17") == (["august"] * 3, ["", "IR", ""], [50, 60, 70]), "early, all together: on tag files three days old the August places, and only the long absences")
tag_files("2027-09-17T17:00:00Z", "2027-09-17T17:00:00Z")
ok(sg_("2027-09-17") == (["ranks", "ranks", "august"], ["Questionable", "IR", ""], [5, 6, 70]), "early, all together: fresh files bring the experts' places and this week's tags, a Thursday team's wait")
ok(sg_("2027-09-17", False) == (["late", "late", "early"], ["Questionable", "IR", "Out"], [5, 6, 7]), "from Week 4 on: every tag and the experts' places, as before")
ok("signs_today(p, clock, ranks, ecr_day, today, early, august)" in open(os.path.join(os.path.dirname(B.__file__), "build_ros.py")).read(), "and the build goes through it")
tag_files()
# his August place: from the Pre-Season board, by position; a missing or short board gives none
os.makedirs(f"{B.ROOT}/data/preseason")
board = [{"id": f"{p}{i}", "pos": p, "adp": 1 + 3 * i + j} for j, p in enumerate(B.MIN_AUGUST) for i in range(B.MIN_AUGUST[p])]
json.dump({"players": board[::-1] + [{"id": "x", "pos": "WR", "adp": None}]}, open(f"{B.ROOT}/data/preseason/2027.json", "w"))
a = B.load_august(2027)
ok(len(a) == len(board) and a[("WR", "WR0")] == 1 and a[("TE", "TE4")] == 5 and ("WR", "x") not in a, "August places by position, best first")
ok(B.load_august(2028) == {}, "no board: none")
json.dump({"players": board[1:]}, open(f"{B.ROOT}/data/preseason/2027.json", "w"))
ok(B.load_august(2027) == {}, "one position a player short: treated as broken")
B.ROOT = r0

# ---- consensus: used when fresh and complete, else status only
d = tempfile.mkdtemp()
rows = [{"fp_page": pg, "id": i * 10 + j, "ecr": i, "scrape_date": "2026-12-18"} for j, pg in enumerate(RB.PAGES) for i in range(1, 61)]
pd.DataFrame(rows).to_csv(f"{d}/ecr.csv", index=False)
pd.DataFrame({"fantasypros_id": [r["id"] for r in rows], "sleeper_id": [f"s{r['id']}" for r in rows]}).to_csv(f"{d}/ids.csv", index=False)
os.environ.update(ROS_ECR_CSV=f"{d}/ecr.csv", ROS_IDS_CSV=f"{d}/ids.csv")
r, day = B.load_consensus("2026-12-21")
ok(len(r) == 240 and r[("QB", "s10")] == 1 and str(day.date()) == "2026-12-18", "consensus ranks by position and Sleeper id")
ok(B.load_consensus("2026-12-31") == ({}, None), "ranks over 10 days old are not used")
pd.DataFrame(rows[:190]).to_csv(f"{d}/ecr.csv", index=False)
ok(B.load_consensus("2026-12-21") == ({}, None), "a short page is not used")
os.environ["ROS_ECR_CSV"] = f"{d}/none.csv"
ok(B.load_consensus("2026-12-21") == ({}, None), "no file: no crash")

# ---- Sleeper's weekly stat lines
mk = lambda i, w, pos="WR", season="2026": {"player_id": str(i), "week": w, "season": season, "player": {"position": pos},
                                            "stats": {"rec": 4.111, "rec_yd": 50, "pts_ppr": 9.1, "adp_dd_ppr": 3, "gp": 1, "bonus_rec_te": .5}}
t = S.week_table([mk(i, 16) for i in range(250)] + [mk(900, 16, "K"), mk(901, 15), mk(902, 16, season="2025")], 2026, 16)
ok(t["cols"] == ["bonus_rec_te", "rec", "rec_yd"] and len(t["p"]) == 250 and t["p"]["7"] == [.5, 4.11, 50], "stat columns only, this week, this season, QB-TE")
ok(S.week_table([mk(i, 16) for i in range(150)], 2026, 16) is None, "a short week is left out")
json.dump({"season": 2026, "asofWeek": 15}, open(f"{d}/ros.json", "w"))
json.dump([mk(i, 16) for i in range(250)], open(f"{d}/proj-16.json", "w"))
run = lambda: subprocess.run([sys.executable, os.path.join(ROOT, "scripts/proj/build_sleeper_week.py"), f"{d}/ros.json", f"{d}/out.json"],
                             env={**os.environ, "SLEEPER_PROJ_DIR": d}, capture_output=True, text=True).returncode
ok(run() == 0 and list(json.load(open(f"{d}/out.json"))["weeks"]) == ["16"], "writes the weeks that loaded")
os.remove(f"{d}/proj-16.json")
before = open(f"{d}/out.json").read()
json.dump([mk(i, 17) for i in range(250)], open(f"{d}/proj-17.json", "w"))
ok(run() == 0 and list(json.load(open(f"{d}/out.json"))["weeks"]) == ["16", "17"], "one week fails: the last build's numbers for it are kept")
json.dump({**json.load(open(f"{d}/out.json")), "season": 2025}, open(f"{d}/out.json", "w"))
ok(run() == 0 and list(json.load(open(f"{d}/out.json"))["weeks"]) == ["17"], "never another season's")
os.remove(f"{d}/proj-17.json")
before = open(f"{d}/out.json").read()
ok(run() == 1 and open(f"{d}/out.json").read() == before, "nothing loaded: the old file stays, and the step fails")
print(f"{n - bad} passed, {bad} failed")
sys.exit(bool(bad))
