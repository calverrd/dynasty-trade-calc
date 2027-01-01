"""The expert consensus ranks in the shown projection with team context kept on (Dec 28 2026; NUMBERS N237; scripts/proj/mix_model_team_cons.json).

  - Same answer as the scikit-learn model that was scored: 64 player-games (fixtures/mix_team_cons_parity.json, written by the lab from its own fitted
    objects; 12 ranked and 4 unranked a position), as they are, with the ranks blank and with the roster inputs blank.
  - Which model a run uses (mix.pick_model): ranks in and team context made -> the new one; no rank at all -> the team model from before, and the
    number is exactly what the page showed before Dec 28; no team context -> the Dec 22 model. A model fit without the ranks is never handed them.
  - A broken or missing ranks feed, or a new model file that can't be read, changes nothing: the run falls back to the number from before.
  - (Opus's check, Dec 28) Ranks that match nobody Sleeper projects are no ranks; a model file that parses but has lost a part is turned down at
    load; each run's log keeps the number it would have shown with the ranks off (field 11), blank if that can't be made.
  - (Dec 29, NUMBERS N260) A man Questionable who missed the last practice loses a point: who counts, exactly how much, and a report without a column cuts nobody.
  - The switch is on in the build, and team context is no longer switched off by it.
Usage: python3 tests/proj/test_mix_cons.py
"""
import ast, contextlib, io, json, os, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "proj"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import mix as MX  # noqa: E402
import team_context as TC  # noqa: E402

SRC = open(os.path.join(ROOT, "scripts", "proj", "build_proj.py"), encoding="utf-8").read()
BLEND = {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}


def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()) as o: r = f(*a, **k)
    return r, o.getvalue()


def builder(*names, **ns):
    """functions out of build_proj.py without running the script (it reads sys.argv and downloads on import)"""
    ns = {"pd": pd, "np": np, "os": os, "json": json, "tempfile": tempfile, "ESPN_ON": False, **ns}
    for n in ast.parse(SRC).body:
        if isinstance(n, ast.FunctionDef) and n.name in names: exec(compile(ast.Module([n], []), n.name, "exec"), ns)
    return ns


class Parity(unittest.TestCase):
    def setUp(self):
        self.m = MX.load_model(MX.MODEL_TEAM_CONS); self.R = json.load(open(os.path.join(ROOT, "tests", "proj", "fixtures", "mix_team_cons_parity.json")))["rows"]
        self.X = pd.DataFrame([r["x"] for r in self.R]).astype(float).assign(position=[r["position"] for r in self.R])

    def test_equals_the_scored_model(self):
        for blank, key in (([], "correction"), (MX.CONS_IN, "correction_no_ranks"), (TC.MATES, "correction_no_rosters")):
            got = MX.correction(self.m, self.X.assign(**{c: np.nan for c in blank})); self.assertLess(np.abs(got - np.array([r[key] for r in self.R])).max(), 1e-6, key)
        a, b, c = (np.array([r[k] for r in self.R]) for k in ("correction", "correction_no_ranks", "correction_no_rosters"))
        ranked = np.array([r["ecr"] is not None for r in self.R]); self.assertEqual((int(ranked.sum()), int((~ranked).sum())), (48, 16))
        self.assertGreater(np.abs(a - b)[ranked].max(), .05); self.assertLess(np.abs(a - b)[~ranked].max(), 1e-9)   # the ranks are read; a player with none has nothing to blank
        self.assertGreater(np.abs(a - c).max(), .05)

    def test_the_consensus_step(self):
        for r in self.R:
            ep = MX.consensus_points(self.m, r["position"], r["ecr"])
            self.assertAlmostEqual(r["today"] if np.isnan(ep) else r["today"] + self.m["we"] * (ep - r["today"]), r["mixed"], places=6)
            if r["ecr"] is not None: self.assertAlmostEqual(ep, r["x"]["ep"], places=6)
            else: self.assertIsNone(r["x"]["ep"])

    def test_the_file(self):
        f = self.m["features"]; self.assertTrue(set(TC.NEW) <= set(f)); self.assertTrue(set(MX.CONS_IN) <= set(f)); self.assertEqual(self.m["trained"], [2018, 2025]); self.assertEqual(self.m["we"], MX.load_model(MX.MODEL_TEAM)["we"])
        team = MX.load_model(MX.MODEL_TEAM)["features"]; self.assertEqual([c for c in f if c not in MX.CONS_IN], team)   # the team model's inputs, in its order, plus the three
        for p, last in (("QB", 32), ("RB", 60), ("WR", 80), ("TE", 32)):
            v = [MX.consensus_points(self.m, p, r) for r in range(1, last + 1)]; self.assertTrue(all(x > y for x, y in zip(v, v[1:])), p)


class Pick(unittest.TestCase):
    def test_which_model(self):
        form = lambda team, ranked: (lambda m, takes: (m["form"], takes))(*MX.pick_model(team, ranked))
        a, b, c, d = form(True, True), form(True, False), form(False, True), form(False, False)
        self.assertIn("consensus + team context", a[0]); self.assertTrue(a[1])
        self.assertIn("team context", b[0]); self.assertNotIn("consensus", b[0]); self.assertFalse(b[1])     # no rank at all: the model from before, and no ranks
        self.assertNotIn("team context", c[0]); self.assertTrue(c[1]); self.assertEqual(d, (c[0], False))    # no team context: the Dec 22 model, with the ranks when there are any

    def test_a_missing_file_falls_to_the_model_before(self):
        keep = MX.MODEL_TEAM_CONS, MX.MODEL_TEAM
        try:
            with tempfile.TemporaryDirectory() as d:
                MX.MODEL_TEAM_CONS = os.path.join(d, "none.json"); (m, takes), said = quiet(MX.pick_model, True, True)
                self.assertEqual(m["form"], MX.load_model(keep[1])["form"]); self.assertFalse(takes); self.assertIn("no usable model", said)   # the team model was fit without the ranks: it gets none
                MX.MODEL_TEAM = os.path.join(d, "none2.json"); (m, takes), _ = quiet(MX.pick_model, True, True); self.assertNotIn("team context", m["form"]); self.assertTrue(takes)
        finally:
            MX.MODEL_TEAM_CONS, MX.MODEL_TEAM = keep

    def test_a_damaged_file_falls_to_the_model_before(self):
        """(Opus's check, Dec 28) a file that still parses but has lost a part: turned down when it is loaded, so the run uses the team model, not the fixed blend."""
        good = MX.load_model(MX.MODEL_TEAM_CONS); keep = MX.MODEL_TEAM_CONS; before = MX.load_model(MX.MODEL_TEAM)["form"]
        def cut(f): m = json.loads(json.dumps(good)); f(m); return m
        def put(m):
            with open(MX.MODEL_TEAM_CONS, "w") as fh: json.dump(m, fh)
        bad = {"no trees_base": lambda m: m.pop("trees_base"), "no we": lambda m: m.pop("we"), "no form": lambda m: m.pop("form"), "no trained": lambda m: m.pop("trained"),
               "trees_base not a number": lambda m: m.update(trees_base=None), "a ridge part gone": lambda m: m["ridge"]["WR"].pop("b0"),
               "a ridge list short": lambda m: m["ridge"]["TE"]["b"].pop(), "a ridge input not in the list": lambda m: m["features"].remove(m["ridge"]["QB"]["f"][0]),
               "a curve short": lambda m: m["curve"]["RB"].pop(), "a tree short": lambda m: m["trees"][3].pop(), "a tree ragged": lambda m: m["trees"][7][2].pop(),
               # (the checker's second pass) the right shape with a spoiled number in it
               "a ridge weight null": lambda m: m["ridge"]["WR"]["b"].__setitem__(0, None), "a curve value null": lambda m: m["curve"]["QB"].__setitem__(1, None),
               "a tree value null": lambda m: m["trees"][5][5].__setitem__(2, None), "a tree link out of range": lambda m: m["trees"][9][3].__setitem__(0, 99),
               "a tree input out of range": lambda m: m["trees"][2][0].__setitem__(0, 9999), "a spread of 0": lambda m: m["ridge"]["RB"]["sd"].__setitem__(0, 0.0),
               "the base not a number": lambda m: m.update(trees_base="x"), "the weight null": lambda m: m.update(we=None)}
        try:
            with tempfile.TemporaryDirectory() as d:
                MX.MODEL_TEAM_CONS = os.path.join(d, "m.json")
                put(good); (m, takes), said = quiet(MX.pick_model, True, True); self.assertEqual((m["form"], takes, said), (good["form"], True, ""))   # the copy itself is fine
                for name, f in bad.items():
                    put(cut(f)); (m, takes), said = quiet(MX.pick_model, True, True)
                    self.assertEqual((m["form"], takes), (before, False), name); self.assertIn("no usable model", said, name)
        finally:
            MX.MODEL_TEAM_CONS = keep
        for f in (MX.MODEL, MX.MODEL_TEAM, MX.MODEL_TEAM_CONS):
            m, said = quiet(MX.load_model, f); self.assertIsNotNone(m, f); self.assertEqual(said, "")   # and the three real files pass

    def test_never_ranks_to_a_model_fit_without_them(self):
        for team in (True, False):
            for ranked in (True, False):
                m, takes = MX.pick_model(team, ranked); self.assertFalse(takes and not set(MX.CONS_IN) <= set(m["features"])); self.assertFalse(takes and not ranked)


class Build(unittest.TestCase):
    """build_proj.build_mix on six WRs of one team, with the ranks feed stubbed: in, empty (last week's list) and broken."""
    def setUp(self):
        self.calls = 0; self.ranks = {str(i): (5.0 + 6 * i, 2.0) for i in range(5)}   # player 5 has no rank
        def feed_in(ids, cur, wk, teams): self.calls += 1; return dict(self.ranks), "2026-12-25"
        self.ns = builder("build_mix", MIX_ON=True, CONSENSUS_ON=True, TEAM_FIX={}, BLEND=BLEND, consensus_ranks=feed_in)
        need = [c for c in MX.load_model(MX.MODEL_TEAM_CONS)["features"] if c not in MX.OWN]
        self.feed = [{"player_id": str(i), "team": "AAA", "stats": {"pts_ppr": 8.0 + i}, "player": {"position": "WR"}} for i in range(6)]
        self.t = pd.DataFrame({c: np.arange(6, dtype=float) for c in need}).assign(sleeper_id=[str(i) for i in range(6)], position="WR", proj=10.0)

    def go(self, team=True, **ns):
        self.ns.update(ns); return quiet(self.ns["build_mix"], self.t, self.feed, None, None, 2026, 17, {"AAA"}, team=team)

    def test_ranks_in(self):
        (D, info), said = self.go(); D = D.set_index("sid")
        self.assertIn("consensus + team context", info["form"]); self.assertEqual((info["consensus"], info["team"], info["ranked"], info["scraped"]), (True, True, 5, "2026-12-25")); self.assertIn("5 with a consensus rank", said)
        m = MX.load_model(MX.MODEL_TEAM_CONS); ep = MX.consensus_points(m, "WR", 5.0); today = 8.0 + .3 * (10.0 - 8.0)
        self.assertAlmostEqual(D.loc["0", "today"], today); self.assertAlmostEqual(D.loc["0", "mixed"], today + m["we"] * (ep - today)); self.assertAlmostEqual(D.loc["5", "mixed"], D.loc["5", "today"])   # no rank: no step
        self.assertTrue(np.isnan(D.loc["5", "consensus"])); self.assertEqual(self.calls, 1)

    def test_no_rank_at_all_is_the_number_from_before(self):
        (D, a), _ = self.go(consensus_ranks=lambda *x: ({}, None)); (E, b), _ = self.go(CONSENSUS_ON=False, consensus_ranks=None)   # with the switch off the feed isn't asked at all
        self.assertEqual(a["form"], b["form"]); self.assertIn("team context", a["form"]); self.assertNotIn("consensus", a["form"]); self.assertEqual((a["consensus"], a["ranked"], a["scraped"]), (True, 0, None)); self.assertFalse(b["consensus"])
        pd.testing.assert_frame_equal(D, E)                                                # last week's list, a feed that is down: exactly what the page showed before
        (F, c), _ = self.go(CONSENSUS_ON=True, consensus_ranks=lambda *x: (dict(self.ranks), "2026-12-25")); self.assertGreater(np.abs(F.delta - D.delta).max(), .2)   # and the ranks, when in, do move it

    def test_a_broken_feed_changes_nothing(self):
        """The real consensus_ranks on a file that isn't the feed: it answers with nothing, and the run is the one from before (the feed's failure crosses into the mix)."""
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "bad.csv"); open(bad, "w").write("<html>503</html>\n"); os.environ["PROJ_CONSENSUS_FILE"] = bad
            try:
                ns = builder("consensus_ranks", "build_mix", MIX_ON=True, CONSENSUS_ON=True, TEAM_FIX={}, BLEND=BLEND, RAW=d, get=lambda *a, **k: None)
                ids = pd.DataFrame({"fantasypros_id": [1], "sleeper_id": [1]})
                (got, when), said = quiet(ns["consensus_ranks"], ids, 2026, 17, {"AAA"}); self.assertEqual((got, when), ({}, None)); self.assertIn("consensus ranks", said)
                (D, a), said = quiet(ns["build_mix"], self.t, self.feed, None, ids, 2026, 17, {"AAA"}, team=True)
            finally:
                del os.environ["PROJ_CONSENSUS_FILE"]
        (E, b), _ = self.go(CONSENSUS_ON=False, consensus_ranks=None); self.assertEqual(a["form"], b["form"]); pd.testing.assert_frame_equal(D, E); self.assertIn("no consensus ranks this run", said)

    def test_new_file_unreadable_with_ranks_in(self):
        """The ranks are in but mix_model_team_cons.json can't be read: the team model runs, and it is handed no ranks (it was fit without them)."""
        (E, b), _ = self.go(CONSENSUS_ON=False, consensus_ranks=None); keep = MX.MODEL_TEAM_CONS
        try:
            with tempfile.TemporaryDirectory() as d:
                MX.MODEL_TEAM_CONS = os.path.join(d, "none.json"); (D, a), said = self.go(CONSENSUS_ON=True, consensus_ranks=lambda *x: (dict(self.ranks), "2026-12-25"))
        finally:
            MX.MODEL_TEAM_CONS = keep
        self.assertEqual(a["form"], b["form"]); self.assertEqual((a["ranked"], a["scraped"]), (0, None)); pd.testing.assert_frame_equal(D, E); self.assertIn("no consensus ranks this run", said)

    def test_ranks_for_nobody_sleeper_projects(self):
        """(Opus's check, Dec 28) ranks only for players Sleeper has no number for this run are no ranks: the number from before, not the new model with nobody ranked."""
        (E, b), _ = self.go(CONSENSUS_ON=False, consensus_ranks=None)
        (D, a), said = self.go(CONSENSUS_ON=True, consensus_ranks=lambda *x: ({"98": (3.0, 1.0), "99": (9.0, 2.0)}, "2026-12-25"))
        self.assertEqual(a["form"], b["form"]); self.assertNotIn("consensus", a["form"]); self.assertEqual((a["ranked"], a["scraped"]), (0, None)); pd.testing.assert_frame_equal(D, E); self.assertIn("no consensus ranks this run", said)
        (F, c), _ = self.go(consensus_ranks=lambda *x: ({"98": (3.0, 1.0), "2": (9.0, 2.0)}, "2026-12-25"))   # one that matches is enough, and only he is ranked
        self.assertIn("consensus + team context", c["form"]); self.assertEqual((c["ranked"], c["scraped"]), (1, "2026-12-25")); self.assertEqual(list(F.sid[F.consensus.notna()]), ["2"])

    def test_the_number_with_the_ranks_off_is_kept(self):
        """(Opus's check, Dec 28) the run log keeps what this run would have shown with the ranks off (field 11), so fresh weeks can be graded against the number it replaced."""
        (E, _), _ = self.go(CONSENSUS_ON=False, consensus_ranks=None); (D, info), _ = self.go(CONSENSUS_ON=True, consensus_ranks=lambda *x: (dict(self.ranks), "2026-12-25"))
        self.assertLess(np.abs(D.no_ranks - E.shown).max(), 1e-12); self.assertGreater(np.abs(D.no_ranks - D.shown).max(), .2)   # the number from before, and not the shown one
        self.assertLess(np.abs(E.no_ranks - E.shown).max(), 1e-12)                                                              # no ranks in: one number
        keep = [n for n in ast.parse(SRC).body if (isinstance(n, ast.FunctionDef) and n.name in ("snapshot", "write_json_atomic"))
                or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("RULED_OUT", "QB6", "TEAM_FIX"))]
        wxd = {"adj": {"AAA": {"WR": -10.0}}}   # the weather in the log's shown number is in the other one too
        with tempfile.TemporaryDirectory() as d:
            ns = {"pd": pd, "np": np, "os": os, "json": json, "OUT": os.path.join(d, "proj.json"), "SL_STATUS_SID": {}, "FIRST_TRAIN": 2013}
            exec(compile(ast.Module(keep, []), "snapshot", "exec"), ns)
            doc = {"season": 2026, "week": 17, "built": "b1", "teams": ["AAA"], "blend": {}, "p": {str(i): [10.0] for i in range(6)}, "mix": info, "wx": wxd}
            feed = self.feed + [{"player_id": "77", "team": "BBB", "stats": {"pts_ppr": 3.0}, "player": {"position": "WR"}}]   # Sleeper projects him; the mix doesn't have him
            quiet(ns["snapshot"], doc, None, feed, D); quiet(ns["snapshot"], {**doc, "built": "b2", "wx": None}, None, self.feed, D.drop(columns=["no_ranks"]))
            quiet(ns["snapshot"], {**doc, "built": "b3", "wx": None, "mix": None}, None, self.feed, None)
            with open(os.path.join(d, "projlog", "2026-w17.json")) as fh: log = json.load(fh)
        import wx
        self.assertEqual(log["fields"][8:], ["shown_ppr", "ranks_in", "shown_no_ranks_ppr"]); s1, s2, s3 = log["snaps"]; k = wx.of(wxd, "AAA", "WR"); self.assertLess(k, 1)
        for r in D.itertuples():
            row = s1["p"][r.sid]; self.assertEqual(len(row), 11); self.assertEqual(row[8], round(r.shown * k, 2)); self.assertEqual(row[10], round(r.no_ranks * k, 2))
            self.assertEqual(s2["p"][r.sid][10], s2["p"][r.sid][8])       # a frame with no such column (an older caller): the shown number
            self.assertEqual(len(s3["p"][r.sid]), 8)                      # no mix this run: the row as it always was
        self.assertTrue(any(s1["p"][s][10] != s1["p"][s][8] for s in s1["p"])); self.assertEqual([s1["p"][str(i)][9] for i in range(6)], [1] * 5 + [None])   # whether he was ranked, never where
        self.assertEqual(s1["p"]["77"], [None, None, 3.0, None, "", "BBB", "WR", None, None, None, None])   # a player the mix has no row for: still 11 fields, the last three blank
        self.assertEqual((s1["model"]["mix"], s3["model"]["mix"]), (info["form"], None))

    def test_the_log_number_fails_soft(self):
        """The model for the ranks-off number can't be read: the shown number is as it was, and the log keeps a blank, not a wrong number."""
        (G, _), _ = self.go(CONSENSUS_ON=True, consensus_ranks=lambda *x: (dict(self.ranks), "2026-12-25")); keep = MX.shown
        def once(*a, **k):
            if not a[2]: raise ValueError("boom")
            return keep(*a, **k)
        try:
            MX.shown = once; (D, info), said = self.go()
        finally:
            MX.shown = keep
        self.assertIn("couldn't be made for the log", said); self.assertTrue(D.no_ranks.isna().all()); pd.testing.assert_frame_equal(D.drop(columns=["no_ranks"]), G.drop(columns=["no_ranks"]))

    def test_no_team_context(self):
        (D, a), _ = self.go(team=False); self.assertNotIn("team context", a["form"]); self.assertEqual(a["ranked"], 5)             # the Dec 22 model was fit with the ranks: it takes them
        (E, b), _ = self.go(team=False, consensus_ranks=lambda *x: ({}, None)); self.assertEqual(b["ranked"], 0); self.assertGreater(np.abs(D.delta - E.delta).max(), .2)

    def test_an_input_missing_still_refuses(self):
        self.t = self.t.drop(columns=["mt_d_t"]); (D, info), said = self.go(); self.assertIsNone(D); self.assertIn("mt_d_t", said); self.assertIn("not used", said)


class MissedPractice(unittest.TestCase):
    """(Dec 29 2026, NUMBERS N260) Questionable on the final report and "did not participate" at the last practice, for his body: a point off."""
    COLS = ["season", "week", "gsis_id", "report_status", "practice_status", "report_primary_injury", "practice_primary_injury"]
    DNP = "Did Not Participate In Practice"
    setUp = Build.setUp

    def report(self, *rows): return pd.DataFrame([dict(zip(self.COLS, r)) for r in rows])

    def test_who(self):
        """One man is cut; each of the others differs from him in one thing."""
        r = self.report((2026, 17, "in", "Questionable", self.DNP, "Ankle", "Ankle"), (2026, 17, "in2", "Questionable", self.DNP + " ", None, "Knee"),
                        (2026, 17, "limited", "Questionable", "Limited Participation in Practice", "Ankle", "Ankle"), (2026, 17, "full", "Questionable", "Full Participation in Practice", "Ankle", "Ankle"),
                        (2026, 17, "midweek", None, self.DNP, None, "Ankle"), (2026, 17, "out", "Out", self.DNP, "Ankle", "Ankle"), (2026, 17, "doubtful", "Doubtful", self.DNP, "Ankle", "Ankle"),
                        (2026, 17, "rest", "Questionable", self.DNP, "Not injury related - resting player", None), (2026, 17, "personal", "Questionable", self.DNP, "Not Injury Related - Personal Matter", "Ankle"),
                        (2026, 17, "coach", "Questionable", self.DNP, None, "Coach's decision"), (2026, 17, "noreason", "Questionable", self.DNP, None, None), (2026, 17, "noline", "Questionable", None, "Ankle", "Ankle"),
                        (2026, 16, "lastweek", "Questionable", self.DNP, "Ankle", "Ankle"), (2025, 17, "lastyear", "Questionable", self.DNP, "Ankle", "Ankle"), (2026, 17, None, "Questionable", self.DNP, "Ankle", "Ankle"))
        self.assertEqual(MX.missed_last_practice(r, 2026, 17), {"in", "in2"}); self.assertEqual(MX.missed_last_practice(r, 2026, 16), {"lastweek"})
        self.assertEqual(MX.missed_last_practice(r.iloc[:0], 2026, 17), set())

    def test_a_report_without_a_column(self):
        r = self.report((2026, 17, "in", "Questionable", self.DNP, "Ankle", "Ankle"))
        for c in self.COLS:
            got, said = quiet(MX.missed_last_practice, r.drop(columns=[c]), 2026, 17); self.assertEqual(got, set()); self.assertIn(c, said)

    def cut(self, missed, **kw):
        self.t["player_id"] = [f"g{i}" for i in range(6)]; self.t.loc[4, "sleeper_id"] = None
        return quiet(self.ns["build_mix"], self.t, self.feed, None, None, 2026, 17, {"AAA"}, team=True, missed=missed, **kw)

    def test_the_cut(self):
        """Exactly a point, in the shown number, what the page adds to Sleeper's and the log's ranks-off number; nobody else moves; it says who."""
        (D, a), said0 = self.cut(set()); (E, b), said = self.cut({"g2", "g4", "nobody"})     # g4 has no Sleeper id here, "nobody" isn't in the build
        self.assertEqual((a["missed"], b["missed"]), ([], ["2"])); self.assertIn("1 point off: 0", said0); self.assertIn("1 point off: 1 (2)", said); self.assertEqual(MX.MISSED_CUT, 1.0)
        for c in ("shown", "delta", "no_ranks"):
            d = dict(zip(D.sid, D[c] - E[c])); self.assertAlmostEqual(d.pop("2"), 1.0, places=9); self.assertEqual(set(d.values()), {0.0})
        keep = ["sid", "position", "sleeper", "today", "consensus", "mixed"]; pd.testing.assert_frame_equal(D[keep], E[keep]); self.assertEqual({k: v for k, v in a.items() if k != "missed"}, {k: v for k, v in b.items() if k != "missed"})

    def test_a_man_who_has_played(self):
        """His team isn't in this run (it has played), so he has no number here to cut: he isn't cut, and he isn't named as cut (the log would grade him)."""
        self.feed[3]["team"] = "BBB"; (D, a), said = self.cut({"g2", "g3"}); self.assertNotIn("3", set(D.sid)); self.assertEqual(a["missed"], ["2"]); self.assertIn("1 point off: 1 (2)", said)

    def test_the_log_names_them(self):
        """January grades the point from the log's `missed`: the men are there in a run that cut somebody, and the key isn't there in one that cut nobody or had no mix."""
        (D, a), _ = self.cut({"g2", "g1"}); keep = [n for n in ast.parse(SRC).body if (isinstance(n, ast.FunctionDef) and n.name in ("snapshot", "write_json_atomic"))
                or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("RULED_OUT", "QB6", "TEAM_FIX"))]
        with tempfile.TemporaryDirectory() as d:
            ns = {"pd": pd, "np": np, "os": os, "json": json, "OUT": os.path.join(d, "proj.json"), "SL_STATUS_SID": {}, "FIRST_TRAIN": 2013}; exec(compile(ast.Module(keep, []), "snapshot", "exec"), ns)
            doc = {"season": 2026, "week": 17, "teams": ["AAA"], "blend": {}, "p": {str(i): [10.0] for i in range(6)}}
            for b, m in (("b1", a), ("b2", {**a, "missed": []}), ("b3", None)): quiet(ns["snapshot"], {**doc, "built": b, "mix": m}, None, self.feed, D)
            with open(os.path.join(d, "projlog", "2026-w17.json")) as fh: s1, s2, s3 = json.load(fh)["snaps"]
        self.assertEqual((s1["missed"], s1["missed_cut"]), (["1", "2"], MX.MISSED_CUT)); [self.assertNotIn(k, s) for k in ("missed", "missed_cut") for s in (s2, s3)]
        r = D.set_index("sid"); [self.assertEqual((s1["p"][k][8], s1["p"][k][10]), (round(r.shown[k], 2), round(r.no_ranks[k], 2))) for k in ("1", "2")]   # the numbers in the log have the point off

    def test_never_below_zero(self):
        D = pd.DataFrame({"sid": ["a", "b"], "sleeper": [1.5, 9.0], "shown": [0.4, 9.5], "delta": [-1.1, 0.5], "no_ranks": [np.nan, 9.0]}); E = MX.cut_missed(D, ["a"])
        self.assertEqual(list(E.shown), [0.0, 9.5]); self.assertEqual(list(E.delta), [-1.5, 0.5]); self.assertTrue(np.isnan(E.no_ranks[0])); self.assertEqual(D.shown[0], 0.4)

    def test_the_build_hands_it_over(self):
        """The set starts empty, is filled from the same report as the rest of the injuries, reaches build_mix, and a failure leaves it empty."""
        self.assertEqual(SRC.count("missed_prac: set = set()"), 1); self.assertEqual(SRC.count("missed_prac = MX0.missed_last_practice(inj, cur, wk)"), 1); self.assertEqual(SRC.count("missed=missed_prac)"), 1)
        i = SRC.index("missed_prac = MX0"); self.assertLess(SRC.rindex("try:", 0, i), i); self.assertIn("except Exception", SRC[i:i + 120])


class NothingGivesARankAway(unittest.TestCase):
    """(Jan 1 2027, owner: no expert's rank in the public repo; Fable's check 37) a made-up list of 96 receivers goes through the real reader, the real mix and the real log. Nothing the run writes or prints may
    hold a rank, or stand in the same order as the ranks: a number worked out from the rank alone can be turned back into it. The log's "consensus_ppr" was one until this day."""
    def run_it(self, d, src=SRC):
        rng = np.random.default_rng(5); n = 96; kick = datetime.now(timezone.utc) + timedelta(days=2); day = kick.astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")
        ecr = np.round(np.sort(rng.uniform(1, 110, n)) + np.linspace(.001, .004, n), 4); rng.shuffle(ecr)
        text = "pos,player_name,team,fantasypros_id,rank,ecr,sd,best,worst,player_opponent,player_game_kickoff_ts,r2p_pts,scrape_date\n" + "".join(
            f"WR,Made Up {i},AAA,{9000 + i},{int((ecr < e).sum()) + 1},{e},2.5,1,200,at BBB,{kick.timestamp()},9.9,2026-12-31\n" for i, e in enumerate(ecr))
        raw = os.path.join(d, "raw"); os.makedirs(raw); open(os.path.join(raw, "games.csv"), "w").write(f"game_type,season,week,gameday,home_team,away_team\nREG,2026,17,{day},BBB,AAA\n")
        open(os.path.join(raw, "fp_latest_weekly.csv"), "w").write(text); got = []
        def get(url, name, optional=False, fresh=False): p = os.path.join(raw, name); open(p, "w").write(text); got.append(p); return p
        keep = [x for x in ast.parse(src).body if (isinstance(x, ast.FunctionDef) and x.name in ("consensus_ranks", "build_mix", "snapshot", "write_json_atomic")) or (isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") in ("RULED_OUT", "QB6"))]
        ns = {"pd": pd, "np": np, "os": os, "json": json, "tempfile": tempfile, "RAW": raw, "get": get, "OUT": os.path.join(d, "proj.json"), "MIX_ON": True, "CONSENSUS_ON": True, "ESPN_ON": False, "TEAM_FIX": {}, "BLEND": BLEND, "SL_STATUS_SID": {}, "FIRST_TRAIN": 2013}
        exec(compile(ast.Module(keep, []), "build", "exec"), ns); ids = pd.DataFrame({"fantasypros_id": [9000 + i for i in range(n)], "sleeper_id": list(range(n))})
        need = [c for c in MX.load_model(MX.MODEL_TEAM_CONS)["features"] if c not in MX.OWN]; sl = np.round(rng.uniform(3, 18, n), 2); ours = np.round(rng.uniform(3, 18, n), 2)
        t = pd.DataFrame({c: rng.uniform(0, 5, n) for c in need}).assign(sleeper_id=[str(i) for i in range(n)], position="WR", proj=ours)
        feed = [{"player_id": str(i), "team": "AAA", "stats": {"pts_ppr": float(sl[i])}, "player": {"position": "WR"}} for i in range(n)]
        (D, info), a = quiet(ns["build_mix"], t, feed, None, ids, 2026, 17, {"AAA"}, team=True); self.assertEqual(info["ranked"], n, a)
        # an older run in this week's log, from before the change: put right when the next run adds to it
        os.makedirs(os.path.join(d, "projlog")); open(os.path.join(d, "projlog", "2026-w17.json"), "w").write(json.dumps({"season": 2026, "week": 17, "blend": {}, "fields": [], "snaps": [{"run": "b0", "p": {str(i): [1.0] + [None] * 7 + [1.0, 20 - ecr[i] / 9, 1.0] for i in range(n)}}]}))
        _, b = quiet(ns["snapshot"], {"season": 2026, "week": 17, "built": "b1", "teams": ["AAA"], "blend": {}, "p": {str(i): [float(ours[i])] for i in range(n)}, "mix": info}, None, feed, D)
        return ecr, got, a + b

    def test_a_man_we_dont_project_keeps_sleepers_number(self):
        """(Fable's check 39) nothing saved may rest on his rank alone. Ten men, the last five without our number."""
        need = [c for c in MX.load_model(MX.MODEL_TEAM_CONS)["features"] if c not in MX.OWN]; rng = np.random.default_rng(3); ids = [str(i) for i in range(10)]
        t = pd.DataFrame({c: rng.uniform(0, 5, 5) for c in need}).assign(sleeper_id=ids[:5], position="WR", proj=[9.0, 8, 7, 6, 5]); feed = [{"player_id": i, "team": "AAA", "stats": {"pts_ppr": 7.0}, "player": {"position": "WR"}} for i in ids]
        see = lambda src: [src({i: (r, 2.0) for i, r in zip(ids, q)}) for q in ([3, 9, 20, 31, 44, 5, 12, 18, 40, 70], [70, 40, 18, 12, 5, 44, 31, 20, 9, 3])]
        def run(ranks): D = MX.shown(t, MX.sleeper_lines(feed), ranks, MX.load_model(MX.MODEL_TEAM_CONS), BLEND).set_index("sid"); return D.loc[ids]
        a, b = see(run); self.assertEqual(a.shown[5:].tolist(), [7.0] * 5); self.assertEqual(b.shown[5:].tolist(), [7.0] * 5); self.assertTrue(a.consensus[5:].isna().all()); self.assertEqual(a.consensus.notna().sum(), 5)
        self.assertGreater((a.shown[:5] - b.shown[:5]).abs().min(), .05)      # the men we project still hear theirs

    def test_an_older_row_of_such_a_man_is_put_right(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "projlog")); f = os.path.join(d, "projlog", "2026-w17.json"); open(f, "w").write(json.dumps({"season": 2026, "week": 17, "blend": {}, "fields": [], "snaps": [{"run": "b0", "p": {"1": [None] + [5.0] * 7 + [6.4, 1, 5.0], "2": [4.0] + [5.0] * 7 + [6.4, 1, 5.2], "3": [None] + [5.0] * 7 + [5.0, None, 5.0]}}]}))
            keep = [x for x in ast.parse(SRC).body if isinstance(x, ast.FunctionDef) and x.name in ("snapshot", "write_json_atomic")]; ns = {"pd": pd, "np": np, "os": os, "json": json, "tempfile": tempfile, "OUT": os.path.join(d, "proj.json"), "TEAM_FIX": {}, "BLEND": BLEND, "SL_STATUS_SID": {}, "FIRST_TRAIN": 2013, "QB6": {}}
            exec(compile(ast.Module(keep, []), "build", "exec"), ns); quiet(ns["snapshot"], {"season": 2026, "week": 17, "built": "b1", "teams": [], "blend": {}, "p": {}}, None, [], None)
            p = json.load(open(f))["snaps"][0]["p"]; self.assertEqual([p[k][8:] for k in "123"], [[5.0, None, 5.0], [6.4, 1, 5.2], [5.0, None, 5.0]])

    def test_no_saved_row_gives_one_back(self):
        """the files as they are: nobody without our own number is marked as ranked, or moved off Sleeper's number by this week's file"""
        import glob; bad = []; proj = json.load(open(os.path.join(ROOT, "data/proj.json")))
        for f in glob.glob(os.path.join(ROOT, "data/projlog/*-w??.json")):
            for sn in json.load(open(f))["snaps"]: bad += [(os.path.basename(f), sn["run"], i) for i, r in sn["p"].items() if len(r) > 9 and r[9] is not None and r[0] is None]
        bad += [i for i, v in (proj.get("m") or {}).items() if v and i not in proj["p"] and i not in ((proj.get("mix") or {}).get("missed") or [])]; self.assertEqual(bad, [])

    def give_away(self, d, ecr, said):
        bad = [f"{e} in the log" for e in ecr if str(e) in said]; n = len(ecr); place = ecr.argsort().argsort()
        for at, _, names in os.walk(d):
            for f in names:
                if f == "games.csv": continue
                s = open(os.path.join(at, f)).read(); bad += [f"{f}: a rank" for e in ecr if str(e) in s]
                if not f.endswith(".json"): bad += [f"{f}: a file of its own"] * ("Made Up" in s); continue
                for sn in json.loads(s)["snaps"]:
                    for k in range(max(map(len, sn["p"].values()))):
                        v = np.array([x if isinstance(x := (sn["p"][str(i)] + [None] * 12)[k], (int, float)) else np.nan for i in range(n)], float)
                        if np.isfinite(v).sum() > n / 2 and np.nanstd(v) > 0 and abs(np.corrcoef(pd.Series(v).rank(), place)[0, 1]) > .97: bad.append(f"{f} {sn['run']}: field {k + 1} stands in the ranks' order")
        return sorted(set(bad))

    def test_the_morning_build(self):
        with tempfile.TemporaryDirectory() as d:
            ecr, got, said = self.run_it(d); self.assertEqual(self.give_away(d, ecr, said), [])
            self.assertEqual(len(got), 1); self.assertFalse(os.path.exists(got[0])); self.assertEqual(os.listdir(os.path.join(d, "raw")), ["games.csv"])   # the list, and a copy an older run left where GitHub keeps files

    def test_it_sees_each_way_out(self):
        for name, a, b in (("the points from the rank alone", "None if pd.isna(r.consensus) else 1,", "None if pd.isna(r.consensus) else round(float(r.consensus), 2),"), ("an older run left as it was", "                r[9] = 1\n", "                pass\n"),
                           ("the list kept in RAW", 'os.path.join(tmp, "list.csv")', '"list.csv"'), ("the older copy left", "            os.remove(old)", "            pass"),
                           ("the ranks printed", 'print(f"  consensus ranks: list is for {key}', 'print(got); print(f"  consensus ranks: list is for {key}')):
            self.assertEqual(SRC.count(a), 1, name)
            with tempfile.TemporaryDirectory() as d: ecr, _, said = self.run_it(d, SRC.replace(a, b).replace("    for sn in log[\"snaps\"]:", "    for sn in log[\"snaps\"][:0]:" if name.startswith("the points") else "    for sn in log[\"snaps\"]:")); self.assertTrue(self.give_away(d, ecr, said), name)


class Switch(unittest.TestCase):
    def test_on_since_dec_28(self):
        """Owner, Dec 28 2026: "turn the consensus on with team context kept on". Until then (his Dec 18 call) that feed was for comparison only."""
        line = next(x for x in SRC.splitlines() if x.startswith("CONSENSUS_ON ="))
        self.assertEqual(line, 'CONSENSUS_ON = True and not os.environ.get("PROJ_CONSENSUS_OFF")')

    def test_team_context_stays_on_with_it(self):
        node = next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "add_context")
        gate = ast.unparse(node.body[1].test); self.assertEqual(gate, "not (MIX_ON and TEAM_ON)"); self.assertNotIn("CONSENSUS_ON", ast.unparse(node))
        self.assertEqual(SRC.count("MX.pick_model(team, bool(ranks))"), 1)
        body = ast.unparse(next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "build_mix"))
        self.assertLess(body.index("k in lines"), body.index("MX.pick_model(team, bool(ranks))"))   # ranks are matched to Sleeper's players before the model is picked


if __name__ == "__main__":
    unittest.main(verbosity=1)
