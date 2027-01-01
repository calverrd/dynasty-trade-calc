"""Scorecard: QB interception rule and model stamp (Dec 20, Fable review 5); who counts as played (Dec 21, Gemini).

Runs the real scripts/proj/scorecard.py on a made-up finished week:
  - a QB whose snapshot row has Sleeper's projected pass_int (8 fields) is graded at pts_ppr - pass_int;
  - a QB from an older 7-field snapshot is graded on pts_ppr as stored, and the week counts one of each in qb_int_rule;
  - a WR with an 8th field of None is untouched (the rule is QB-only);
  - the week lists the snapshot's model stamp.
Failure injection: the same week with the rule off (field 8 removed) must grade the QB's Sleeper number 1 point worse.
Offensive-snap rule, on the same week:
  - a WR with offensive snaps and no stat line is graded as 0.0 and counted in no_stat_line;
  - a special-teams-only player with a stat line and 0 offensive snaps is dropped, and a QB like that isn't in qb_int_rule;
  - a player whose snap row has no Sleeper id is still graded through his stat line, with the name spelled another way
    (D.J. ... Jr. / DJ ...); a namesake on the other team who never took an offensive snap is not;
  - a week with no snap rows for one team, or no snap file, waits.
The experts' ranks and the missed-practice point (Dec 30), on the same week:
  - "ranks" holds only players with a rank and a number with the ranks off; "missed_practice" only the men the snapshot names, the point back on with their weather;
  - a man cut to 0, one without a rank, an older row without the fields: in neither; a week without them has neither block.
Usage: python3 tests/proj/test_scorecard_qb_int.py [repo root]
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
SC = os.path.join(ROOT, "scripts", "proj", "scorecard.py")


SNAPS = [("Q One", "P1", "AAA", 60, 0), ("Q Two", "P2", "BBB", 60, 0), ("W Three", "P3", "AAA", 50, 0)]
STAT0 = ",0,0,0,0,0,0,0,0\n"


def run(rows, model=True, snaps=SNAPS, stats=(), extra=None):
    with tempfile.TemporaryDirectory() as d:
        raw, data = os.path.join(d, "raw"), os.path.join(d, "data")
        os.makedirs(raw); os.makedirs(os.path.join(data, "projlog"))
        with open(os.path.join(raw, "games.csv"), "w") as f:
            f.write("season,week,game_type,gameday,gametime,home_team,away_team,home_score,away_score\n")
            f.write("2026,13,REG,2026-12-06,13:00,AAA,BBB,20,17\n")
        with open(os.path.join(raw, "db_playerids.csv"), "w") as f:
            f.write("gsis_id,sleeper_id,pfr_id\nG1,101,P1\nG2,102,P2\nG3,103,P3\nG4,104,P4\nG5,105,P5\nG6,106,\nG7,107,P7\nG8,108,P8\n")
        if snaps is not None:
            with open(os.path.join(raw, "snaps_2026.csv"), "w") as f:
                f.write("season,week,game_type,player,pfr_player_id,team,offense_snaps,st_snaps\n")
                f.writelines(f"2026,13,REG,{n},{p},{t},{o},{s}\n" for n, p, t, o, s in snaps)
        with open(os.path.join(raw, "stats_2026.csv"), "w") as f:
            f.write("player_id,player_display_name,week,season_type,team,fantasy_points_ppr,passing_yards,passing_tds,passing_interceptions,"
                    "rushing_yards,rushing_tds,rushing_fumbles_lost,receiving_fumbles_lost,sack_fumbles_lost\n")
            f.write("G1,Q One,13,REG,AAA,18,250,1,2,10,0,0,0,0\n")   # QB with the new 8th field
            f.write("G2,Q Two,13,REG,BBB,18,250,1,2,10,0,0,0,0\n")   # QB on an old 7-field row
            f.write("G3,W Three,13,REG,AAA,12,0,0,0,0,0,0,0,0\n")      # WR
            f.writelines(f"{g},{n},13,REG,{t},{pts}{STAT0}" for g, n, t, pts in stats)
        snap = {"run": "2026-12-05T15:00Z", "teams": ["AAA", "BBB"], "p": rows}
        if model:
            snap["model"] = {"first_train": 2013, "sha": "abc1234"}
        snap.update(extra or {})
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
# who counts as played
wr = lambda tm, o, s: [o, None, s, None, "", tm, "WR", None]
more = {**new, "104": wr("AAA", 5.0, 2.0), "105": wr("AAA", 3.0, 1.0), "106": wr("BBB", 8.0, 9.0), "107": wr("AAA", 4.0, 4.0),
        "108": [6.0, None, 7.0, None, "", "BBB", "QB", 0.5]}
sn = SNAPS + [("Quiet Four", "P4", "AAA", 22, 3), ("Gunner Five", "P5", "AAA", 0, 17), ("DJ Six", "PX", "BBB", 40, 0), ("D.J. Six", "P7", "AAA", 0, 9),
              ("Holder Eight", "P8", "BBB", 0, 6)]
sx = [("G5", "Gunner Five", "AAA", 0), ("G6", "D.J. Six Jr.", "BBB", 10), ("G7", "D.J. Six", "AAA", 0), ("G8", "Holder Eight", "BBB", 0)]
w1 = run(more, snaps=sn, stats=sx)
W = w1["final"]["WR"]
ok("WRs graded: the starter, the silent one and the unmatched one; not the two special-teamers", W["n"] == 3, W["n"])
ok("no stat line = 0.0 points, counted once", w1["no_stat_line"] == 1 and abs(W["sleeper"]["mae"] - (0 + 2 + 1) / 3) < 2e-3, (w1["no_stat_line"], W["sleeper"]["mae"]))
ok("his miss is our full 5.0", abs(W["ours"]["mae"] - (0 + 5 + 2) / 3) < 2e-3, W["ours"]["mae"])
ok("qb_int_rule sums to the QBs graded (the holder isn't one)", sum(w1["qb_int_rule"].values()) == w1["final"]["QB"]["n"] == 2, (w1["qb_int_rule"], w1["final"]["QB"]["n"]))
w2 = run(more, snaps=[x for x in sn if x[0] != "DJ Six"], stats=sx)
ok("injection: without his snap row the unmatched WR drops out", w2["final"]["WR"]["n"] == 2, w2["final"]["WR"]["n"])
ok("one team's snaps missing: the week waits", run(new, snaps=[x for x in SNAPS if x[2] != "BBB"])["status"] == "waiting for snap counts", "")
ok("no snap file: the week waits", run(new, snaps=None)["status"] == "waiting for snap counts", "")
# the ranks and the missed-practice point: rows with fields 9 to 11 (shown, consensus, shown with the ranks off)
full = {"101": [18.0, None, 18.0, None, "", "AAA", "QB", 1.0, 16.0, 17.0, 19.0], "102": new["102"], "103": [12.0, None, 12.0, None, "Questionable", "AAA", "WR", None, 9.9, None, 9.5],
        "104": [5.0, None, 2.0, None, "Questionable", "AAA", "WR", None, 0.0, 1.0, 0.4]}
w3 = run(full, snaps=sn, extra={"missed": ["103", "104", "102"], "wx": {"AAA": {"WR": -10.0}}})
R, M = w3.get("ranks") or {}, w3.get("missed_practice") or {}
ok("ranks: the two men with a rank, not the one without or the old row", R.get("ALL", {}).get("n") == 2, R.get("ALL"))
ok("ranks: the QB missed by 2 as shown (16 for 18) and by 1 without them (19)", abs(R["QB"]["shown"]["mae"] - 2) < 1e-9 and abs(R["QB"]["no_ranks"]["mae"] - 1) < 1e-9, R.get("QB"))
ok("missed practice: one man (not the one cut to 0, nor the old row without a shown number)", M.get("ALL", {}).get("n") == 1 and list(M) == ["WR", "ALL"], M)
ok("his point goes back on with the weather: 9.9 + 0.9 = 10.8, a miss of 1.2 for 2.1", abs(M["WR"]["no_cut"]["mae"] - 1.2) < 2e-3 and abs(M["WR"]["shown"]["mae"] - 2.1) < 2e-3, M.get("WR"))
ok("the record's own numbers don't move with the new blocks", w3["final"]["QB"] == w["final"]["QB"], w3["final"]["QB"])
ok("a week whose log has neither: no block", "ranks" not in w and "missed_practice" not in w, sorted(w))
w5 = run(full, snaps=sn, extra={"missed": ["103"], "missed_cut": 2.0, "wx": {"AAA": {"WR": -10.0}}})
ok("a run that took off 2 gets 2 back, whatever the size is now: 9.9 + 1.8 = 11.7, a miss of 0.3", abs(w5["missed_practice"]["WR"]["no_cut"]["mae"] - .3) < 2e-3, w5.get("missed_practice"))
# a run with ESPN in (fields 12 and 13): the ranks are graded on the numbers without it, and ESPN has its own block; he who has no number there is in it too
es = {"101": full["101"][:8] + [14.0, 17.0, 19.0, 11.0, 16.0], "103": full["103"] + [None, 11.5], "104": full["104"] + [3.0, None]}
w6 = run(es, snaps=sn); R6, E6 = w6.get("ranks") or {}, w6.get("espn") or {}
ok("ESPN in: the ranks' two numbers are 16 and 19 for 18, as without ESPN, not 14; the man whose number without ESPN is missing is in neither", R6.get("ALL", {}).get("n") == 1 and R6["QB"]["shown"]["mae"] == 2 and R6["QB"]["no_ranks"]["mae"] == 1, R6)
ok("ESPN's own block: 14 shown for 16 without it, and the receiver 9.9 for 11.5; one of the two has a number there", E6.get("ALL", {}).get("n") == 2 and E6["QB"]["shown"]["mae"] == 4 and E6["QB"]["no_espn"]["mae"] == 2 and abs(E6["WR"]["no_espn"]["mae"] - .5) < 2e-3 and E6["numbered"] == 1, E6)
ok("no ESPN in the log: no block", "espn" not in w3 and "espn" not in w, sorted(w3))
w4 = run(full, snaps=sn, extra={"wx": {"AAA": {"WR": -10.0}}})
ok("injection: nobody named as missed, no block", "missed_practice" not in w4 and "ranks" in w4, sorted(w4))
print("## Scorecard: QB interception rule and who counts as played\n" + "\n".join("- " + p for p in passes) + ("\n## FAIL\n" + "\n".join("- " + f for f in fails) if fails else ""))
sys.exit(1 if fails else 0)
