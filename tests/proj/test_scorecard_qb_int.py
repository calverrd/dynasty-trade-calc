"""Scorecard QB interception rule and model stamp (Dec 20, Fable review 5).

Runs the real scripts/proj/scorecard.py on a made-up finished week:
  - a QB whose snapshot row has Sleeper's projected pass_int (8 fields) is graded at pts_ppr - pass_int;
  - a QB from an older 7-field snapshot is graded on pts_ppr as stored, and the week counts one of each in qb_int_rule;
  - a WR with an 8th field of None is untouched (the rule is QB-only);
  - the week lists the snapshot's model stamp.
Failure injection: the same week with the rule off (field 8 removed) must grade the QB's Sleeper number 1 point worse.
Usage: python3 tests/proj/test_scorecard_qb_int.py [repo root]
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
SC = os.path.join(ROOT, "scripts", "proj", "scorecard.py")


def run(rows, model=True):
    with tempfile.TemporaryDirectory() as d:
        raw, data = os.path.join(d, "raw"), os.path.join(d, "data")
        os.makedirs(raw); os.makedirs(os.path.join(data, "projlog"))
        with open(os.path.join(raw, "games.csv"), "w") as f:
            f.write("season,week,game_type,gameday,gametime,home_team,away_team,home_score,away_score\n")
            f.write("2026,13,REG,2026-12-06,13:00,AAA,BBB,20,17\n")
        with open(os.path.join(raw, "db_playerids.csv"), "w") as f:
            f.write("gsis_id,sleeper_id\nG1,101\nG2,102\nG3,103\n")
        with open(os.path.join(raw, "stats_2026.csv"), "w") as f:
            f.write("player_id,week,season_type,team,fantasy_points_ppr,passing_yards,passing_tds,passing_interceptions,"
                    "rushing_yards,rushing_tds,rushing_fumbles_lost,receiving_fumbles_lost,sack_fumbles_lost\n")
            f.write("G1,13,REG,AAA,18,250,1,2,10,0,0,0,0\n")   # QB with the new 8th field
            f.write("G2,13,REG,BBB,18,250,1,2,10,0,0,0,0\n")   # QB on an old 7-field row
            f.write("G3,13,REG,AAA,12,0,0,0,0,0,0,0,0\n")      # WR
        snap = {"run": "2026-12-05T15:00Z", "teams": ["AAA", "BBB"], "p": rows}
        if model:
            snap["model"] = {"first_train": 2013, "sha": "abc1234"}
        json.dump({"season": 2026, "week": 13, "blend": {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}, "snaps": [snap]},
                  open(os.path.join(data, "projlog", "2026-w13.json"), "w"))
        p = subprocess.run([sys.executable, SC, raw, data], capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(f"scorecard.py failed:\n{p.stdout}\n{p.stderr}")
        return json.load(open(os.path.join(data, "proj-scorecard.json")))["weeks"]["2026-13"]


fails, passes = [], []
ok = lambda n, c, d="": (passes if c else fails).append(f"{n}  ({d})")
# Sleeper projects both QBs 18.0 pts_ppr with 1.0 interception; actual 18. On the -2 rule Sleeper's QB PPR is 17.0 (miss 1).
new = {"101": [18.0, None, 18.0, None, "", "AAA", "QB", 1.0],
       "102": [18.0, None, 18.0, None, "", "BBB", "QB"],
       "103": [12.0, None, 12.0, None, "", "AAA", "WR", None]}
w = run(new)
ok("graded", w.get("status") == "graded", w.get("status"))
ok("qb_int_rule counts one fixed, one old", w.get("qb_int_rule") == {"fixed": 1, "old": 1}, w.get("qb_int_rule"))
qb = w["final"]["QB"]["sleeper"]
ok("QB Sleeper MAE: 1.0 for the fixed row, 0 for the old row, average 0.5", abs(qb["mae"] - 0.5) < 1e-6, qb["mae"])
ok("QB Sleeper bias -0.5", abs(qb["bias"] + 0.5) < 1e-6, qb["bias"])
ok("WR untouched (8th field None)", abs(w["final"]["WR"]["sleeper"]["mae"]) < 1e-9, w["final"]["WR"]["sleeper"]["mae"])
ok("model stamp listed", w.get("models") == [json.dumps({"first_train": 2013, "sha": "abc1234"})], w.get("models"))
# failure injection: drop the 8th field everywhere -> both QBs graded on 18.0, MAE 0, and both counted old
old = {k: v[:7] for k, v in new.items()}
w0 = run(old, model=False)
ok("rule off: QB Sleeper MAE 0 (the -1 rule)", abs(w0["final"]["QB"]["sleeper"]["mae"]) < 1e-9, w0["final"]["QB"]["sleeper"]["mae"])
ok("rule off: qb_int_rule all old", w0.get("qb_int_rule") == {"fixed": 0, "old": 2}, w0.get("qb_int_rule"))
ok("rule off: no model stamp", w0.get("models") == [], w0.get("models"))
print("## Scorecard QB interception rule\n" + "\n".join("- " + p for p in passes) + ("\n## FAIL\n" + "\n".join("- " + f for f in fails) if fails else ""))
sys.exit(1 if fails else 0)
