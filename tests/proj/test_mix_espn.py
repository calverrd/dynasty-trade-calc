"""ESPN's weekly points as one more source in the shown projection (held: build_proj.ESPN_ON is off; scripts/proj/espn_week.py, mix.MODEL_ESPN; J24, J153).

  - Off is off: nothing is asked of ESPN and the number is the one without it, to the digit.
  - On: read from its page for the right season, week and kind of row; used only with a model fit on it, which needs the ranks and team context too; the number moves by what the model gives its three inputs.
  - A feed that is down, a page that isn't filled in for the week, too few men, a model file that is missing or spoiled: the number from before, exactly.
  - The log keeps ESPN's points and what the page would have shown without them (fields 12 and 13), with the weather and the missed-practice point in the second.
No network. Usage: python3 tests/proj/test_mix_espn.py
"""
import ast, json, os, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "scripts", "proj"), os.path.dirname(os.path.abspath(__file__))]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import espn_week as EW  # noqa: E402
import mix as MX  # noqa: E402
from test_mix_cons import BLEND, SRC, builder, quiet  # noqa: E402

B = {"es": .30, "esgap": .10, "has_es": .05}                                             # the made-up model's weights on a standardized input


def model(path):
    """the live model with ESPN's three inputs added by hand, every position alike: nothing fitted here, so what a point of ESPN's is worth is known"""
    m = json.load(open(MX.MODEL_TEAM_CONS)); m["form"] = "made up, with ESPN"; at = len(m["features"]) - 3; assert m["features"][at:] == ["isQB", "isRB", "isWR"]
    m["features"][at:at] = MX.ESPN_IN
    for t in m["trees"]: t[0] = [f + 3 if f >= at else f for f in t[0]]
    for r in m["ridge"].values():
        for k, v in B.items(): r["f"].append(k); r["med"].append(0.); r["mu"].append(0.); r["sd"].append(1.); r["b"].append(v)
    json.dump(m, open(path, "w"))


def row(pid, pts, pos=3, season=2026, week=17, src=1, split=1): return {"player": {"id": pid, "defaultPositionId": pos, "stats": [{"seasonId": season, "scoringPeriodId": week, "statSourceId": src, "statSplitTypeId": split, "appliedTotal": pts}]}}


class Page(unittest.TestCase):
    def test_the_right_rows(self):
        doc = {"players": [row(1, 11.5), row(2, 9., week=16), row(3, 9., season=2025), row(4, 9., src=0), row(5, 9., split=0), row(6, 9., pos=5), row(7, None), {"player": {}}, {}, row(8, 0), row(-16, 4., pos=16)]}
        self.assertEqual(EW.parse(doc, 2026, 17), {"1": 11.5, "8": 0.0})

    def test_trouble_gives_nothing(self):
        def down(*a): raise OSError("503")
        for f in (down, lambda *a: {}, lambda *a: {"messages": ["no"]}, lambda *a: [], lambda *a: {"players": None}):
            got, said = quiet(EW.read, 2026, 17, f); self.assertEqual(got, {}); self.assertIn("ESPN: not used", said)

    def test_a_page_not_filled_in(self):
        ln = {str(i): {"sl": 3. + i} for i in range(10)}; sid = {f"e{i}": str(i) for i in range(12)}; raw = {f"e{i}": 6. for i in range(12)}; use = lambda r, t=("A",): quiet(EW.by_sleeper, r, sid, ln, t)[0]
        self.assertEqual(use(raw), {str(i): 6. for i in range(10)})                       # only men Sleeper projects
        one = {**raw, "e5": 0.}; self.assertEqual(use(one)["5"], 0.)                     # one of nine at 0 (ruled out there) is a forecast
        self.assertEqual(use({**one, "e6": 0.}), {})                                      # two of nine: over a fifth, a hole
        self.assertEqual(use({**one, "e5": 6., "e1": 0., "e6": 0.}), {})                  # a man at 4 exactly counts (sl 3 + 1)
        ten = {str(i): {"sl": 9.} for i in range(10)}; self.assertEqual(len(quiet(EW.by_sleeper, {**raw, "e5": 0., "e6": 0.}, sid, ten, ("A",))[0]), 10)      # two of ten, a fifth and no more: used
        self.assertEqual(use({**raw, "e0": 0.})["0"], 0.)                                 # a man Sleeper has under 4 doesn't count toward it
        self.assertEqual(use(raw, ("A", "B", "C")), {}); self.assertEqual(use({}), {})    # ten men for three teams: broken


class Pick(unittest.TestCase):
    def test_which_model(self):
        keep = MX.MODEL_ESPN
        try:
            with tempfile.TemporaryDirectory() as d:
                MX.MODEL_ESPN = os.path.join(d, "m.json"); model(MX.MODEL_ESPN); form = lambda *a: quiet(MX.pick_model, *a)[0][0]["form"]
                self.assertEqual(form(True, True, True), "made up, with ESPN")
                for team, ranked in ((True, True), (True, False), (False, True), (False, False)):
                    self.assertEqual(form(team, ranked), form(team, ranked, False))
                    if not (team and ranked): self.assertEqual(form(team, ranked, True), form(team, ranked))      # never scored without both: not used
                MX.MODEL_ESPN = os.path.join(d, "none.json"); (m, t), said = quiet(MX.pick_model, True, True, True); self.assertEqual((m["form"], t), (form(True, True), True)); self.assertIn("no usable model", said)
        finally: MX.MODEL_ESPN = keep

    def test_held(self):
        self.assertFalse(os.path.exists(MX.MODEL_ESPN), "the model with ESPN in it waits for J24's January exam")
        line = next(n for n in ast.parse(SRC).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "ESPN_ON"); had = os.environ.pop("PROJ_ESPN_ON", None); ns = {"os": os}; exec(compile(ast.Module([line], []), "x", "exec"), ns); self.assertIs(ns["ESPN_ON"], False)
        if had is not None: os.environ["PROJ_ESPN_ON"] = had
        for f in os.listdir(os.path.join(ROOT, ".github", "workflows")): self.assertNotIn("PROJ_ESPN_ON", open(os.path.join(ROOT, ".github", "workflows", f), encoding="utf-8").read(), f)


class Build(unittest.TestCase):
    """build_proj.build_mix on six receivers of one team, ESPN's page stubbed"""
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.keep = MX.MODEL_ESPN, EW.fetch, EW.read; MX.MODEL_ESPN = os.path.join(self.d.name, "m.json"); model(MX.MODEL_ESPN)
        need = [c for c in MX.load_model(MX.MODEL_TEAM_CONS)["features"] if c not in MX.OWN]; self.feed = [{"player_id": str(i), "team": "AAA", "stats": {"pts_ppr": 8.0 + i}, "player": {"position": "WR"}} for i in range(6)]
        self.t = pd.DataFrame({c: np.arange(6, dtype=float) for c in need}).assign(sleeper_id=[str(i) for i in range(6)], player_id=[f"g{i}" for i in range(6)], position="WR", proj=10.0)
        self.ids = pd.DataFrame({"espn_id": [100. + i for i in range(6)] + [None], "sleeper_id": [float(i) for i in range(6)] + [9.]}); self.pts = {100 + i: 12. - i for i in range(5)}      # the sixth has no ESPN number
        self.asked = 0

    def tearDown(self): MX.MODEL_ESPN, EW.fetch, EW.read = self.keep; self.d.cleanup()

    def go(self, on=True, page=None, ranks=True, team=True, missed=()):
        def fetch(s, w): self.asked += 1; self.assertEqual((s, w), (2026, 17)); return page() if page else {"players": [row(k, v) for k, v in self.pts.items()]}
        EW.read = lambda s, w, real=self.keep[2]: real(s, w, fetch)
        ns = builder("build_mix", "espn_points", MIX_ON=True, CONSENSUS_ON=ranks, ESPN_ON=on, TEAM_FIX={}, BLEND=BLEND, consensus_ranks=lambda *a: ({str(i): (5. + 6 * i, 2.) for i in range(6)}, "2026-12-25")); return quiet(ns["build_mix"], self.t, self.feed, None, self.ids, 2026, 17, {"AAA"}, team=team, missed=missed)

    def test_off(self):
        (D, a), _ = self.go(on=False); self.assertEqual(self.asked, 0); self.assertNotIn("espn", a); self.assertNotIn("espn", D); self.assertIn("consensus + team context", a["form"])

    def test_on_moves_by_what_the_model_says(self):
        (D, a), _ = self.go(); (E, b), _ = self.go(on=False); D, E = D.set_index("sid"), E.set_index("sid"); self.assertEqual((a["form"], a["espn"], self.asked), ("made up, with ESPN", 5, 1))
        for i in range(6):
            sl = 8. + i; es = self.pts.get(100 + i, sl); has = float(100 + i in self.pts); self.assertAlmostEqual(D.loc[str(i), "shown"] - E.loc[str(i), "shown"], (B["es"] * es + B["esgap"] * (es - sl) + B["has_es"] * has) / 2, places=9)
        self.assertTrue(np.isnan(D.loc["5", "espn"])); self.assertEqual(D.loc["0", "espn"], 12.); np.testing.assert_allclose(D.no_espn, E.shown); np.testing.assert_allclose(D.no_ranks, E.no_ranks)

    def test_trouble_is_the_number_from_before(self):
        (E, b), _ = self.go(on=False)
        def down(): raise OSError("503")
        for what, page in (("down", down), ("empty", lambda: {"players": []}), ("all at 0", lambda: {"players": [row(k, 0.) for k in self.pts]}), ("last week's", lambda: {"players": [row(k, v, week=16) for k, v in self.pts.items()]}), ("two men", lambda: {"players": [row(k, v) for k, v in list(self.pts.items())[:2]]})):
            (D, a), said = self.go(page=page); self.assertEqual(a, b, what); pd.testing.assert_frame_equal(D, E); self.assertIn("ESPN: not used" if what != "empty" and what != "last week's" else "ESPN: 0 players", said, what)
        model(MX.MODEL_ESPN); m = json.load(open(MX.MODEL_ESPN)); m["ridge"]["WR"]["b"].pop(); json.dump(m, open(MX.MODEL_ESPN, "w")); (D, a), said = self.go(); self.assertEqual(a, b); self.assertIn("no usable model", said); pd.testing.assert_frame_equal(D, E)      # and no fields 12 and 13 in the log
        for kw in (dict(ranks=False), dict(team=False)): (D, a), _ = self.go(**kw); (E, b), _ = self.go(on=False, **kw); self.assertEqual(a, b); pd.testing.assert_frame_equal(D, E)

    def test_a_number_for_the_log_never_takes_the_shown_one_down(self):
        (D, a), said = self.go(); self.assertIn("1 of 6 players have no number there", said); self.assertNotIn("at 0 there", said); real = MX.pick_model; n = []
        def breaks(*x):
            n.append(x)
            if len(n) == 2: raise ValueError("spoiled")
            return real(*x)
        try: MX.pick_model = breaks; (E, b), said = self.go()
        finally: MX.pick_model = real
        self.assertEqual(a, b); self.assertTrue(E.no_espn.isna().all()); self.assertIn("without ESPN couldn't be made for the log", said); pd.testing.assert_frame_equal(D.drop(columns=["no_espn"]), E.drop(columns=["no_espn"]))

    def test_the_run_says_who_stands_at_0(self):
        self.pts[104] = 0.; (_, _), said = self.go(); self.assertIn("at 0 there and 10 or more at Sleeper: 4", said)

    def test_the_log(self):
        (D, info), _ = self.go(missed=("g1",)); (E, _), _ = self.go(on=False, missed=("g1",)); np.testing.assert_allclose(D.no_espn, E.shown); import wx
        keep = [n for n in ast.parse(SRC).body if (isinstance(n, ast.FunctionDef) and n.name in ("snapshot", "write_json_atomic")) or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("RULED_OUT", "QB6", "TEAM_FIX"))]
        ns = {"pd": pd, "np": np, "os": os, "json": json, "OUT": os.path.join(self.d.name, "proj.json"), "SL_STATUS_SID": {}, "FIRST_TRAIN": 2013}; exec(compile(ast.Module(keep, []), "snapshot", "exec"), ns)
        wxd = {"adj": {"AAA": {"WR": -10.0}}}; doc = {"season": 2026, "week": 17, "built": "b1", "teams": ["AAA"], "blend": {}, "p": {str(i): [10.0] for i in range(6)}, "mix": info, "wx": wxd}; feed = self.feed + [{"player_id": "77", "team": "BBB", "stats": {"pts_ppr": 3.0}, "player": {"position": "WR"}}]
        f = os.path.join(self.d.name, "projlog", "2026-w17.json"); quiet(ns["snapshot"], {**doc, "built": "b0"}, None, feed, E); self.assertEqual(len(json.load(open(f))["fields"]), 11)      # an off run's log is the one from before
        quiet(ns["snapshot"], doc, None, feed, D); quiet(ns["snapshot"], {**doc, "built": "b2"}, None, feed, E); log = json.load(open(f)); k = wx.of(wxd, "AAA", "WR"); self.assertEqual(log["fields"][11:], ["espn_ppr", "shown_no_espn_ppr"])
        s0, s1, s2 = (s["p"] for s in log["snaps"]); self.assertEqual({len(v) for v in s0.values()} | {len(v) for v in s2.values()}, {11}); self.assertEqual(s1["0"][11:], [12.0, round(float(E.set_index("sid").loc["0", "shown"]) * k, 2)]); self.assertEqual(s1["5"][11], None); self.assertEqual(s1["0"][:11][:8], s0["0"][:8]); self.assertEqual(len(s1["77"]), 11)


if __name__ == "__main__": unittest.main()
