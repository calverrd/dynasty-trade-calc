"""The learned mix behind the shown projection (scripts/proj/mix.py, Dec 22 2026) and what feeds it.

  - Same answer as the scikit-learn model that was scored: 70 player-games (fixtures/mix_parity.json, written by the lab from its own
    fitted objects), with the consensus ranks in and with them missing.
  - The consensus is ON in the build since Dec 28 2026 (the owner's call; test_mix_cons.py has the model it uses and the fallbacks).
  - Fails soft: no model file, a broken one, no Sleeper feed. A player we have no number for keeps Sleeper's number.
  - Consensus rules: last week's list and games already kicked off give nothing.
  - Retractable roofs (build_proj.fill_roofs): a blank roof counts as closed at a retractable stadium only, and only before the game.
  - The live scorecard grades the shown number from the week it is logged, and leaves older weeks alone.
  - Later in the week a team that has played keeps its mix, not only its own numbers and ranges (build_proj.carry_over; found by an outside review, Dec 22).
  - An input the model expects and the build doesn't have switches the mix off for that run, by name.
  - Each run's log keeps Sleeper's return date for the players it has as ruled out and still projects (Dec 22, for January's test of old tags).
Usage: python3 tests/proj/test_mix.py
"""
import ast, contextlib, io, json, math, os, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))   # not sys.argv: other files in this folder rewrite it under discover
sys.path.insert(0, os.path.join(ROOT, "scripts", "proj"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import mix as MX  # noqa: E402

BLEND = {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}
SRC = open(os.path.join(ROOT, "scripts", "proj", "build_proj.py"), encoding="utf-8").read()


def builder(name):
    """One function out of build_proj.py, without running the script (it reads sys.argv and downloads on import)."""
    node = next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == name)
    ns = {"pd": pd, "np": np}
    exec(compile(ast.Module([node], []), name, "exec"), ns)
    return ns[name]


class Parity(unittest.TestCase):
    def setUp(self):
        self.m = MX.load_model()
        self.rows = json.load(open(os.path.join(ROOT, "tests", "proj", "fixtures", "mix_parity.json")))["rows"]

    def frame(self, ranks):
        X = pd.DataFrame([r["x"] for r in self.rows]).astype(float)
        if not ranks:
            X[["ep", "epgap", "ecr_sd"]] = np.nan
        return X.assign(position=[r["position"] for r in self.rows])

    def test_correction_equals_the_scored_model(self):
        for ranks, key in ((True, "correction"), (False, "correction_no_ranks")):
            got = MX.correction(self.m, self.frame(ranks))
            gap = np.abs(got - np.array([r[key] for r in self.rows])).max()
            self.assertLess(gap, 1e-5, f"{key}: largest gap {gap}")
        a, b = (np.array([r[k] for r in self.rows]) for k in ("correction", "correction_no_ranks"))
        self.assertGreater(np.abs(a - b).max(), 0.05)   # the two cases really differ, so both were tested

    def test_consensus_step(self):
        for r in self.rows:
            ep = MX.consensus_points(self.m, r["position"], r["ecr"])
            want = r["mixed"]
            got = r["today"] if math.isnan(ep) else r["today"] + self.m["we"] * (ep - r["today"])
            self.assertAlmostEqual(got, want, places=4)

    def test_curve_falls_with_rank(self):
        for p, last in (("QB", 32), ("RB", 60), ("WR", 80), ("TE", 32)):
            v = [MX.consensus_points(self.m, p, r) for r in range(1, last + 1)]
            self.assertTrue(all(a > b for a, b in zip(v, v[1:])), p)


class Shown(unittest.TestCase):
    def setUp(self):
        self.m = MX.load_model()
        feed = [{"player_id": "1", "team": "AAA", "stats": {"pts_ppr": 18.0, "pass_int": 1.0, "pass_yd": 250}, "player": {"position": "QB"}},
                {"player_id": "2", "team": "AAA", "stats": {"pts_ppr": 12.0, "rec": 5.0}, "player": {"position": "WR"}},
                {"player_id": "3", "team": "BBB", "stats": {"pts_ppr": 0}, "player": {"position": "WR"}},
                {"player_id": "4", "team": "BBB", "stats": {"pts_ppr": 9.0}, "player": {"position": "K"}}]
        self.lines = MX.sleeper_lines(feed)

    def test_lines(self):
        self.assertEqual(set(self.lines), {"1", "2"})            # no projection or no position of ours: left out
        self.assertAlmostEqual(self.lines["1"]["sl"], 17.0)      # QBs at -2 an interception (Sleeper's feed counts -1)
        self.assertAlmostEqual(self.lines["2"]["sl"], 12.0)

    def test_no_number_of_ours_keeps_sleeper(self):
        t = pd.DataFrame({"sleeper_id": ["1"], "position": ["QB"], "proj": [20.0]})
        D = MX.shown(t, self.lines, {}, self.m, BLEND).set_index("sid")
        self.assertEqual(float(D.loc["2", "delta"]), 0.0)
        self.assertAlmostEqual(float(D.loc["1", "today"]), 17.0 + 0.6 * 3.0)
        self.assertLess(abs(float(D.loc["1", "shown"]) - float(D.loc["1", "today"])), 3.0)
        self.assertAlmostEqual(float(D.loc["1", "delta"]), float(D.loc["1", "shown"]) - 17.0)

    def test_rank_moves_him_we_of_the_way(self):
        t = pd.DataFrame({"sleeper_id": ["2"], "position": ["WR"], "proj": [12.0]})
        D = MX.shown(t, self.lines, {"2": (3.0, 1.0)}, self.m, BLEND).set_index("sid")
        ep = MX.consensus_points(self.m, "WR", 3.0)
        self.assertAlmostEqual(float(D.loc["2", "mixed"]), 12.0 + self.m["we"] * (ep - 12.0), places=6)
        # (Jan 1 2027, check 39) without a number of ours his rank isn't used
        D = MX.shown(pd.DataFrame({"sleeper_id": [], "position": [], "proj": []}), self.lines, {"2": (3.0, 1.0)}, self.m, BLEND).set_index("sid"); self.assertEqual(float(D.loc["2", "shown"]), 12.0)

    def test_fails_soft(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(MX.load_model(os.path.join(d, "none.json")))
            bad = os.path.join(d, "bad.json")
            open(bad, "w").write("{\"features\": []}")
            self.assertIsNone(MX.load_model(bad))
        self.assertEqual(MX.sleeper_lines([]), {})
        self.assertEqual(len(MX.shown(pd.DataFrame({"sleeper_id": [], "proj": []}), {}, {}, self.m, BLEND)), 0)


class Consensus(unittest.TestCase):
    def rows(self, hours):
        k = (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()
        return [{"pos": "WR", "ecr": 4.0, "sd": 1.5, "team": "AAA", "fp_id": "9", "kickoff_utc": k},
                {"pos": "K", "ecr": 1.0, "sd": 1.0, "team": "AAA", "fp_id": "8", "kickoff_utc": k}]

    def test_rules(self):
        ids, teams = {"9": "2", "8": "7"}, {"AAA"}
        self.assertEqual(MX.consensus(self.rows(30), (2026, 16), 2026, 16, ids, teams), {"2": (4.0, 1.5)})
        self.assertEqual(MX.consensus(self.rows(30), (2026, 15), 2026, 16, ids, teams), {})   # last week's list
        self.assertEqual(MX.consensus(self.rows(-1), (2026, 16), 2026, 16, ids, teams), {})   # his game has kicked off
        self.assertEqual(MX.consensus(self.rows(30), (2026, 16), 2026, 16, ids, {"BBB"}), {})

    def test_on_and_can_be_switched_off(self):
        """Owner, Dec 18 2026: that feed is for comparison only. Dec 28: "turn the consensus on with team context kept on" (NUMBERS N237). PROJ_CONSENSUS_OFF=1
        gives the number from before; this test changes with the owner's call."""
        line = next(x for x in SRC.splitlines() if x.startswith("CONSENSUS_ON ="))
        self.assertTrue(line.startswith("CONSENSUS_ON = True"), line); self.assertIn("PROJ_CONSENSUS_OFF", line)


class CarryOver(unittest.TestCase):
    """Saturday's run, after AAA and LA have played (Thursday). Players: 1 and 2 on AAA, 3 on LA with no number of ours, 4 on BBB, 5 on BBB ruled out since, 6 on BBB."""
    TEAM = {"1": "AAA", "2": "AAA", "4": "BBB", "5": "BBB", "6": "BBB"}
    FEED = {**TEAM, "3": "LA", "7": ""}

    def docs(self):
        prev = {"season": 2026, "week": 16, "teams": ["AAA", "BBB", "LA"], "mix": {"players": 6}, "p": {"1": [12.0], "2": [9.0], "4": [14.0], "5": [8.0]},
                "m": {"1": 1.5, "2": -0.8, "3": 0.4, "4": 2.0, "5": 0.7, "7": 0.2}, "r": {"1": [5, 11, 18, 13.5], "2": [2, 7, 12, 8.0], "4": [6, 13, 20, 15.0], "5": [1, 6, 11, 7.0]}}
        now = {"season": 2026, "week": 16, "teams": ["BBB"], "mix": {"players": 2}, "p": {"4": [13.0], "6": [5.0]}, "m": {"4": 1.1, "6": 0.3}, "r": {"4": [6, 12, 19, 14.0], "6": [0, 4, 9, 5.0]}}
        return now, prev

    def go(self, now, prev):
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()) as o:
            d = builder("carry_over")(now, prev, self.TEAM, self.FEED, {"BBB"})
        self.said = o.getvalue()
        return d

    def test_played_teams_keep_the_whole_number(self):
        now, prev = self.docs(); d = self.go(now, prev)
        self.assertEqual(d["p"], {"1": [12.0], "2": [9.0], "4": [13.0], "6": [5.0]})
        self.assertEqual(d["m"], {"1": 1.5, "2": -0.8, "3": 0.4, "4": 1.1, "6": 0.3})     # 3: no number of ours, found by Sleeper's team; 4: this run's
        self.assertEqual(set(d["r"]), {"1", "2", "4", "6"}); self.assertEqual(d["carried"], 2); self.assertEqual(d["mix"], now["mix"]); self.assertEqual(d["teams"], ["BBB"])
        self.assertIn("2 players", self.said); self.assertIn("3 with their mix", self.said)
        # what the page shows for a played player with ranges is what it showed before kickoff: every carried p has its m and its range
        self.assertTrue(all(s in d["m"] and s in d["r"] for s in ("1", "2")))

    def test_ruled_out_and_unknown_stay_out(self):
        d = self.go(*self.docs())
        for k in ("p", "m", "r"): self.assertNotIn("5", d[k])                             # on a team still to play: dropped by this run on purpose
        self.assertNotIn("7", d["m"])                                                     # no team anywhere: not guessed

    def test_run_without_a_mix(self):
        now, prev = self.docs(); del now["m"], now["mix"]; d = self.go(now, prev)
        self.assertEqual(d["m"], {"1": 1.5, "2": -0.8, "3": 0.4}); self.assertNotIn("mix", d)   # the page reads "no mix this run; started games keep theirs"

    def test_nothing_to_carry(self):
        now, prev = self.docs(); old = {k: v for k, v in prev.items() if k not in ("m", "mix")}
        self.assertEqual(self.go(now, old)["m"], now["m"])                                # a file from before the mix
        self.assertIs(self.go(now, {**prev, "week": 15}), now); self.assertIs(self.go(now, None), now); self.assertEqual(self.docs()[0], now)   # another week; no file; the run's own doc isn't touched

    def moved(self, prev_tm, team, feed, now_m=None):
        """One more player, 8, on team `prev_tm` in the last file; `team` is his last game's, `feed` is Sleeper's today. None: the file has no team for him."""
        now, prev = self.docs(); now["tm"] = {"4": "BBB", "6": "BBB"}
        prev["p"]["8"], prev["m"]["8"], prev["r"]["8"] = [10.0], 0.9, [3, 9, 15, 10.9]
        prev["tm"] = {"1": "AAA", "2": "AAA", "3": "LA", "4": "BBB", "5": "BBB", **({"8": prev_tm} if prev_tm else {})}
        if now_m is not None: now["m"]["8"] = now_m
        with contextlib.redirect_stdout(io.StringIO()):
            return builder("carry_over")(now, prev, {**self.TEAM, "8": team}, {**self.FEED, "8": feed}, {"BBB"})

    def test_a_number_goes_by_the_team_it_was_made_for(self):
        """(Dec 28, JANUARY_PROCESS section 7) AAA and LA have played, BBB hasn't."""
        # made for BBB's game, then he signed with AAA: that number is for a game he left. By today's teams alone it was kept
        for team in ("BBB", "AAA"):
            d = self.moved("BBB", team, "AAA")
            for k in ("p", "m", "r", "tm"): self.assertNotIn("8", d[k], (team, k))
        d = self.moved(None, "AAA", "AAA"); self.assertEqual((d["p"]["8"], d["m"]["8"]), ([10.0], 0.9))   # no team on file for him: today's teams, as before
        # played for AAA on Thursday, then moved to another team that has played, or was let go: his number before kickoff stays
        for feed in ("LA", "", "AAA"):
            d = self.moved("AAA", "AAA", feed); self.assertEqual((d["p"]["8"], d["m"]["8"], d["tm"]["8"]), ([10.0], 0.9, "AAA"), feed)
        # played for AAA, now on BBB, who play on Sunday: the old number isn't for that game; this run's own is
        d = self.moved("AAA", "AAA", "BBB"); self.assertNotIn("8", d["p"]); self.assertNotIn("8", d["m"])
        d = self.moved("AAA", "AAA", "BBB", now_m=0.2); self.assertNotIn("8", d["p"]); self.assertEqual(d["m"]["8"], 0.2)

    def test_a_kept_number_keeps_its_team_run_after_run(self):
        now, prev = self.docs(); now["tm"] = {"4": "BBB", "6": "BBB"}; prev["tm"] = {"1": "AAA", "2": "AAA", "3": "LA", "4": "BBB", "5": "BBB"}
        d = self.go(now, prev); self.assertEqual(d["tm"], {"1": "AAA", "2": "AAA", "3": "LA", "4": "BBB", "6": "BBB"})
        again, _ = self.docs(); again["tm"] = dict(now["tm"]); e = self.go(again, d); self.assertEqual((e["p"], e["m"], e["tm"]), (d["p"], d["m"], d["tm"]))
        for bad in (None, [], "x"):                                                       # a file from before "tm", or a spoiled one: as it was
            now, prev = self.docs(); now["tm"] = {"4": "BBB", "6": "BBB"}; prev["tm"] = bad; d = self.go(now, prev)
            self.assertEqual(set(d["m"]), {"1", "2", "3", "4", "6"}); self.assertEqual(d["tm"]["3"], "LA")

    def test_no_game_left(self):
        """His last game was for BBB, still to play, so the builder would project him there; he is on another team now."""
        f, todo, all_ = builder("no_game_left"), {"BBB", "CCC"}, {"AAA", "BBB", "CCC", "LA", "BYE"}
        who = lambda team, feed: f({"8": team}, {} if feed is None else {"8": feed}, todo, all_)
        self.assertEqual(who("BBB", "AAA"), {"8"}); self.assertEqual(who("BBB", "BYE"), {"8"})   # played, or no game this week
        for feed in ("BBB", "CCC", "", None, "???"): self.assertEqual(who("BBB", feed), set(), feed)   # same team, one still to play, none, not in the feed, an unknown code
        self.assertEqual(who("AAA", "LA"), set())                                         # his own team has played: carry_over's business

    def test_main_uses_it(self):
        self.assertEqual(SRC.count("carry_over(doc, prev, team_of, feed_team, set(teams_todo))"), 1)
        self.assertEqual(SRC.count("moved = no_game_left(team_of, feed_team, teams_todo,"), 1)
        self.assertIn("or r.sleeper_id in moved:", SRC); self.assertIn("if sid not in moved}", SRC); self.assertEqual(SRC.count('doc["tm"] = '), 1)


class Inputs(unittest.TestCase):
    def test_all_named_and_a_missing_one_caught(self):
        m = MX.load_model(); need = [c for c in m["features"] if c not in MX.OWN]
        full = pd.DataFrame({c: [1.0, 2.0] for c in need}); gone, blank, n = MX.check_inputs(m, full); self.assertEqual((gone, blank, n), ([], [], len(need))); self.assertGreater(n, 40)
        gone, blank, _ = MX.check_inputs(m, full.rename(columns={need[3]: "renamed"}).assign(**{need[5]: np.nan})); self.assertEqual((gone, blank), ([need[3]], [need[5]]))

    def test_build_mix_refuses(self):
        import contextlib, io
        node = next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "build_mix")
        ns = {"pd": pd, "np": np, "MIX_ON": True, "CONSENSUS_ON": False, "ESPN_ON": False, "TEAM_FIX": {}, "BLEND": BLEND, "consensus_ranks": None}
        exec(compile(ast.Module([node], []), "build_mix", "exec"), ns)
        m = MX.load_model(); need = [c for c in m["features"] if c not in MX.OWN]
        feed = [{"player_id": str(i), "team": "AAA", "stats": {"pts_ppr": 8.0 + i}, "player": {"position": "WR"}} for i in range(6)]
        t = pd.DataFrame({c: np.arange(6, dtype=float) for c in need}).assign(sleeper_id=[str(i) for i in range(6)], position="WR", proj=10.0)
        def go(x):
            with contextlib.redirect_stdout(io.StringIO()) as o: r = ns["build_mix"](x, feed, None, None, 2026, 16, {"AAA"})
            return r, o.getvalue()
        (D, info), said = go(t); self.assertEqual(len(D), 6); self.assertIn(f"all {len(need)} builder inputs present", said)
        (D, info), said = go(t.drop(columns=[need[0]])); self.assertIsNone(D); self.assertIsNone(info); self.assertIn(need[0], said); self.assertIn("not used", said)


class Roofs(unittest.TestCase):
    def test_fill(self):
        g = []
        for s in (2024, 2025):
            for wk in range(1, 9):
                g += [dict(season=s, week=wk, home_team="RET", roof="closed" if wk % 4 else "open", home_score=20.0),
                      dict(season=s, week=wk, home_team="OUT", roof="outdoors", home_score=20.0),
                      dict(season=s, week=wk, home_team="DOM", roof="dome", home_score=20.0)]
        g += [dict(season=2025, week=9, home_team="OUT", roof="closed", home_score=20.0)]   # one odd neutral-site game doesn't make it retractable
        g += [dict(season=2026, week=16, home_team=t, roof=None, home_score=None) for t in ("RET", "OUT", "DOM")]
        g += [dict(season=2026, week=15, home_team="RET", roof=None, home_score=24.0)]      # already played: left as the source has it
        G = pd.DataFrame(g)
        self.assertEqual(builder("fill_roofs")(G, 2026), ["16|RET"])
        now = G[(G.season == 2026) & (G.week == 16)].set_index("home_team").roof
        self.assertEqual(now["RET"], "closed")
        self.assertTrue(pd.isna(now["OUT"]) and pd.isna(now["DOM"]))
        self.assertTrue(G[(G.season == 2026) & (G.week == 15)].roof.isna().all())


    def test_lines_file(self):
        """data/lines.json (kickers' dome bonus, Schedule Edge) gets the same rule: one function, kept alike in both builders."""
        other = open(os.path.join(ROOT, "scripts", "proj", "build_lines.py"), encoding="utf-8").read()
        body = lambda src: next(ast.dump(n) for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "fill_roofs")
        self.assertEqual(body(SRC), body(other))
        import build_lines as BL
        with tempfile.TemporaryDirectory() as d:
            rows = ["season,week,game_type,gameday,gametime,home_team,away_team,spread_line,total_line,roof,home_score,away_score"]
            for s in (2024, 2025):
                rows += [f"{s},{w},REG,{s}-10-{w:02d},13:00,ATL,CAR,3,44,{'open' if w == 3 else 'closed'},20,17" for w in range(1, 6)]
                rows += [f"{s},{w},REG,{s}-10-{w:02d},13:00,CHI,CAR,3,44,outdoors,20,17" for w in range(1, 6)]
            rows += ["2026,15,REG,2026-12-20,13:00,ATL,CAR,3,44,open,20,17", "2026,16,REG,2026-12-27,13:00,ATL,TB,3,44,,,", "2026,16,REG,2026-12-27,13:00,CHI,GB,3,44,,,"]
            open(os.path.join(d, "games.csv"), "w").write("\n".join(rows) + "\n")
            BL.main(d, os.path.join(d, "lines.json"))
            doc = json.load(open(os.path.join(d, "lines.json")))
            roof = {(r[0], r[1]): r[5] for r in doc["g"]}
            self.assertEqual(roof[(16, "ATL")], "closed")       # a coming game under a retractable roof
            self.assertEqual(roof[(15, "ATL")], "open")         # a played one keeps what the source says
            self.assertIsNone(roof[(16, "CHI")])                # an open-air stadium is left alone
            self.assertEqual(doc["roofs_assumed"], ["16|ATL"])


class Scorecard(unittest.TestCase):
    """scripts/proj/scorecard.py on the made-up week of test_scorecard_qb_int.py, with fields 9-10 on two of the three rows."""

    def test_mix_block(self):
        src = open(os.path.join(ROOT, "tests", "proj", "test_scorecard_qb_int.py"), encoding="utf-8").read()
        ns = {"__file__": "x", "__name__": "helper"}
        argv, sys.argv = sys.argv, ["x", ROOT]
        try:
            exec(compile(src.split("\nfails, passes")[0], "helper", "exec"), ns)
        finally:
            sys.argv = argv
        old = {"101": [18.0, None, 18.0, None, "", "AAA", "QB", 1.0], "103": [10.0, None, 14.0, None, "", "AAA", "WR", None]}
        self.assertNotIn("mix", ns["run"](old))
        new = {"101": old["101"] + [16.5, None], "103": old["103"] + [12.5, 13.0], "102": [18.0, None, 18.0, None, "", "BBB", "QB"]}
        w = ns["run"](new)
        self.assertEqual(w["mix"]["ALL"]["n"], 2)                                  # the row with no shown number isn't in it
        self.assertAlmostEqual(w["mix"]["WR"]["shown"]["mae"], 0.5)                # actual 12.0
        self.assertAlmostEqual(w["mix"]["WR"]["blend"]["mae"], abs(14 + 0.3 * -4 - 12))
        self.assertAlmostEqual(w["mix"]["QB"]["shown"]["mae"], 1.5)                # actual 18.0
        self.assertEqual(w["mix"]["ranked"], 1)
        self.assertEqual(w["final"]["ALL"]["n"], 3)


class ReturnDates(unittest.TestCase):
    """(Dec 22) each run's log keeps Sleeper's return date for everyone it has as ruled out and still projects, beside the rows, which don't change"""
    def test_log(self):
        def row(sid, tag, pts, back=None):
            return {"player_id": sid, "date": "2026-12-27", "team": "KC", "stats": {} if pts is None else {"pts_ppr": pts},
                    "player": {"position": "WR", "injury_status": tag, "metadata": {"injury_return_date": back} if back else None}}
        feed = [row("1", "Out", 12.5, "2026-12-27"), row("2", "IR", 8.0), row("3", "Out", 0), row("4", "Out", None), row("5", "Questionable", 9.0, "2026-12-27"),
                row("6", None, 15.0), row("7", "Doubtful", 3.1, "2027-01-03")]
        keep = [n for n in ast.parse(SRC).body if (isinstance(n, ast.FunctionDef) and n.name in ("snapshot", "write_json_atomic"))
                or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("RULED_OUT", "QB6", "TEAM_FIX"))]
        with tempfile.TemporaryDirectory() as d:
            ns = {"pd": pd, "np": np, "os": os, "json": json, "OUT": os.path.join(d, "proj.json"), "SL_STATUS_SID": {}, "FIRST_TRAIN": 2013}
            exec(compile(ast.Module(keep, []), "snapshot", "exec"), ns)
            with contextlib.redirect_stdout(io.StringIO()):
                ns["snapshot"]({"season": 2026, "week": 16, "built": "2026-12-22T15:35Z", "teams": ["KC"], "blend": {}, "p": {"1": [10.0]}}, None, feed)
            with open(os.path.join(d, "projlog", "2026-w16.json")) as f:
                s = json.load(f)["snaps"][0]
        self.assertEqual(s["back"], {"1": ["Out", "2026-12-27", "2026-12-27"], "2": ["IR", None, "2026-12-27"], "7": ["Doubtful", "2027-01-03", "2026-12-27"]})
        self.assertEqual(s["p"]["1"][:7], [10.0, None, 12.5, None, "Out", "KC", "WR"])
        self.assertEqual(sorted(s["p"]), ["1", "2", "3", "5", "6", "7"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
