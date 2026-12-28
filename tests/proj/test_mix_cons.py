"""The expert consensus ranks in the shown projection with team context kept on (Dec 28 2026; NUMBERS N237; scripts/proj/mix_model_team_cons.json).

  - Same answer as the scikit-learn model that was scored: 64 player-games (fixtures/mix_team_cons_parity.json, written by the lab from its own fitted
    objects; 12 ranked and 4 unranked a position), as they are, with the ranks blank and with the roster inputs blank.
  - Which model a run uses (mix.pick_model): ranks in and team context made -> the new one; no rank at all -> the team model from before, and the
    number is exactly what the page showed before Dec 28; no team context -> the Dec 22 model. A model fit without the ranks is never handed them.
  - A broken or missing ranks feed, or a new model file that can't be read, changes nothing: the run falls back to the number from before.
  - The switch is on in the build, and team context is no longer switched off by it.
Usage: python3 tests/proj/test_mix_cons.py
"""
import ast, contextlib, io, json, os, sys, tempfile, unittest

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
    ns = {"pd": pd, "np": np, "os": os, "json": json, **ns}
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

    def test_no_team_context(self):
        (D, a), _ = self.go(team=False); self.assertNotIn("team context", a["form"]); self.assertEqual(a["ranked"], 5)             # the Dec 22 model was fit with the ranks: it takes them
        (E, b), _ = self.go(team=False, consensus_ranks=lambda *x: ({}, None)); self.assertEqual(b["ranked"], 0); self.assertGreater(np.abs(D.delta - E.delta).max(), .2)

    def test_an_input_missing_still_refuses(self):
        self.t = self.t.drop(columns=["mt_d_t"]); (D, info), said = self.go(); self.assertIsNone(D); self.assertIn("mt_d_t", said); self.assertIn("not used", said)


class Switch(unittest.TestCase):
    def test_on_since_dec_28(self):
        """Owner, Dec 28 2026: "turn the consensus on with team context kept on". Until then (his Dec 18 call) that feed was for comparison only."""
        line = next(x for x in SRC.splitlines() if x.startswith("CONSENSUS_ON ="))
        self.assertEqual(line, 'CONSENSUS_ON = True and not os.environ.get("PROJ_CONSENSUS_OFF")')

    def test_team_context_stays_on_with_it(self):
        node = next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "add_context")
        gate = ast.unparse(node.body[1].test); self.assertEqual(gate, "not (MIX_ON and TEAM_ON)"); self.assertNotIn("CONSENSUS_ON", ast.unparse(node))
        self.assertEqual(SRC.count("MX.pick_model(team, bool(ranks))"), 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
