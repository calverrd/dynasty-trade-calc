"""Offline tests for J7's January lab (scripts/backtests/j7_lines_step). Made-up data: nothing real is scored.
Run: python3 -m unittest discover -s tests/proj -p "test_j7_lab.py" -v"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]; BT = ROOT / "scripts" / "backtests"; sys.path[:0] = [str(BT), str(BT / "stack_lab")]
TMP = tempfile.mkdtemp(); os.environ["LAB_DIR"] = os.environ["RAW_DIR"] = TMP       # stack_lab's modules read these when they load
s = importlib.util.spec_from_file_location("lab_j7", BT / "j7_lines_step" / "lab.py"); L = importlib.util.module_from_spec(s); s.loader.exec_module(L)

TEAMS = [f"T{i:02d}" for i in range(16)]; SHAPE = ["QB", "RB", "RB", "WR", "WR", "WR", "TE"]; BASE = {"QB": 17.0, "RB": 9.0, "WR": 8.0, "TE": 6.0}


def quiet(f, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): r = f(*a, **k)
    return r, b.getvalue()


class Step(unittest.TestCase):
    COEF = {2025: {"run": (10.0, 0.5, 0.0), "pass": (0.0, 2.0, 1.0)}}; K = {"run": 1.0, "pass": 0.5}

    def test_the_factor_by_hand(self):
        sums = pd.DataFrame([[2025, 1, "A", "run", 20.0], [2025, 1, "A", "pass", 100.0], [2025, 1, "B", "run", 20.0], [2025, 1, "C", "pass", 50.0]], columns=L.KEY + ["sum"]); ln = pd.DataFrame([[2025, 1, "A", 24.0, 4.0], [2025, 1, "C", 2.0, -9.0]], columns=["season", "week", "team", "imp", "spr"])
        f = L.steps(sums, ln, self.COEF, self.K).f.tolist(); self.assertAlmostEqual(f[0], (22 / 20) ** 0.5); self.assertAlmostEqual(f[1], (52 / 50) ** 0.5); self.assertTrue(np.isnan(f[2])); self.assertEqual(f[3], 1.0)   # B has no line; C's target is below 0

    def test_both_sides_of_a_game(self):
        t = L.by_team(pd.DataFrame(dict(season=[2025], week=[1], home_team=["H"], away_team=["V"], spread_line=[6.0], total_line=[46.0]))).set_index("team"); self.assertEqual((t.imp["H"], t.spr["H"], t.imp["V"], t.spr["V"]), (26.0, 6.0, 20.0, -6.0))

    def test_what_the_page_shows(self):
        z = pd.DataFrame({"has_ours": [1.0, 0.0, 1.0], L.MODEL: [12.0, 99.0, -0.4], "inc": [10.0, 7.0, 1.0]}); self.assertEqual(L.page_number(z).tolist(), [12.0, 7.0, 0.0])

    def test_who_is_in_a_team_sum(self):
        k = dict(season=2025, week=1); z = pd.DataFrame([dict(k, team="LA", position="WR", page=10.0)])
        O = pd.DataFrame([dict(k, team="LA", position="WR", sid="1", sl=9.0, ours=11.0, onfield=True, inpool=True), dict(k, team="LA", position="RB", sid="2", sl=np.nan, ours=3.0, onfield=True, inpool=True),
                          dict(k, team="LA", position="RB", sid="3", sl=np.nan, ours=4.0, onfield=True, inpool=False), dict(k, team="LA", position="TE", sid="4", sl=2.0, ours=2.5, onfield=False, inpool=True)])
        S = pd.DataFrame([dict(k, sid="1", spos="WR", steam="LAR", sl=9.0), dict(k, sid="4", spos="TE", steam="LAR", sl=2.0), dict(k, sid="5", spos="K", steam="LAR", sl=8.0), dict(k, season=2019, sid="6", spos="RB", steam="LAR", sl=8.0)])
        m = L.members(z, O, S, "page"); self.assertEqual(m.groupby("grp").v.sum().to_dict(), {"pass": 12.0, "run": 3.0}); self.assertEqual(set(m.team), {"LA"})   # shown 10 + the TE who sat 2; ours alone 3; nobody twice, no kicker


class Rule(unittest.TestCase):
    OK = dict(d=-0.1, lo=-0.2, hi=-0.01, wins=3, seasons=4, worse=[], mae=-0.01, pairs=0.001)

    def test_every_condition_can_stop_it(self):
        self.assertTrue(all(L.passes(self.OK).values()))
        for k, v in dict(hi=0.01, wins=2, worse=["TE"], mae=0.001, pairs=-0.001).items(): self.assertEqual(sum(not x for x in L.passes(dict(self.OK, **{k: v})).values()), 1, k)

    def test_both_lines_have_to_pass_and_a_veto_counts(self):
        bad = dict(self.OK, hi=0.01); self.assertEqual(L.decide(dict(a=self.OK, b=self.OK), {"x": dict(lo=-0.1), "y": None}), "PASS on both")
        self.assertTrue(L.decide(dict(a=self.OK, b=bad), {}).startswith("NO PASS: b")); self.assertTrue(L.decide(dict(a=bad, b=self.OK), {}).startswith("NO PASS: a")); self.assertEqual(L.decide(dict(a=self.OK, b=self.OK), {"x": dict(lo=0.01)}), "VETOED: x")

    def test_projecting_lower_is_not_skill(self):
        rng = np.random.default_rng(3); r = pd.DataFrame(dict(position=rng.choice(L.POS, 400), base=rng.uniform(2, 20, 400))); r["c"] = r.base - 1.5; self.assertLess(float((L.matched(r, "c", "base") - r.base).abs().max()), 1e-9)

    def test_the_range_uses_the_wider_grouping(self):
        r = pd.DataFrame(dict(player_id=np.repeat(range(20), 30), season=2025, week=np.tile(range(1, 31), 20))); d = np.repeat(np.random.default_rng(1).normal(0, 1, 20), 30)      # all of it between players
        lo, hi = L.span(d, r, np.random.default_rng(2)); self.assertGreater(hi - lo, 0.4)

    def test_the_live_record_from_saved_misses(self):
        rng = np.random.default_rng(5); W, P = {}, []
        for w in (13, 14, 15):
            f = {}
            for p in L.POS:
                y, b = rng.uniform(0, 20, 40), rng.uniform(0, 20, 40); c = 0.9 * b + 0.3; P.append(pd.DataFrame(dict(position=p, ppr=y, base=b, c=c))); g = lambda e: dict(rmse=float((e ** 2).mean() ** 0.5), bias=float(e.mean())); f[p] = dict(n=40, blend=g(b - y), blend_tdgm=g(c - y))
            W[f"2026-{w}"] = dict(status="graded", top_down_blend_test=dict(final=f))
        r = pd.concat(P, ignore_index=True); want = ((L.matched(r, "c", "base") - r.ppr) ** 2 - (r.base - r.ppr) ** 2).mean(); W["2026-16"] = dict(status="waiting"); v = L.live(dict(weeks=W)); self.assertAlmostEqual(v["d"], want, places=9); self.assertEqual(len(v["weeks"]), 3); self.assertIsNone(L.live(dict(weeks={})))


class Compare(unittest.TestCase):
    def test_a_position_that_gets_worse_is_named(self):
        rng = np.random.default_rng(9); r = pd.DataFrame([dict(season=y, week=w, position=p, player_id=f"{p}{i}", base=rng.uniform(2, 20)) for y in (2022, 2023) for w in range(1, 9) for p in L.POS for i in range(20)]); r["ppr"] = r.base + rng.normal(0, 3, len(r))
        r["c"] = np.where(r.position == "TE", r.base + rng.normal(0, 4, len(r)), r.base + 0.5 * (r.ppr - r.base)); v, t = quiet(L.compare, r, "c", "base", "x"); self.assertEqual(v["worse"], ["TE"]); self.assertEqual((v["wins"], v["seasons"]), (2, 2)); self.assertLess(v["d"], 0)

    def test_each_number_is_scaled_by_its_own_team_sum(self):
        z = pd.DataFrame([dict(season=2025, week=1, team=t, position="RB", grp="run", page=10.0, inc=20.0) for t in ("A", "B")]); O = pd.DataFrame(dict(season=[2025], week=[1], team=["A"], position=["RB"], sid=["1"], sl=[1.0], ours=[1.0], onfield=[True], inpool=[True]))
        S = pd.DataFrame(dict(season=[2019], week=[1], sid=["9"], spos=["RB"], steam=["A"], sl=[1.0])); G = pd.DataFrame(dict(season=[2025], week=[1], game_type=["REG"], home_team=["A"], away_team=["B"], spread_line=[0.0], total_line=[40.0]))
        r, _ = quiet(L.build, z, O, S, G, G.assign(total_line=90.0), {2025: {"run": (0.0, 1.0, 0.0)}}, {"run": 1.0}); r = r.iloc[0]
        self.assertAlmostEqual(r.page_close, 10 * 2 ** 0.5); self.assertAlmostEqual(r.inc_close, 20.0); self.assertAlmostEqual(r.page_tue, 10 * 4.5 ** 0.5); self.assertAlmostEqual(r.inc_tue, 20 * 2.25 ** 0.5)


class EndToEnd(unittest.TestCase):
    """The whole command on made-up folders. In one world the lines tell the truth about team totals; in the other Tuesday's lines are noise."""

    def world(self, d, tuesday, final=True, weeks=(1, 2, 3, 4, 16)):
        rng = np.random.default_rng(11); raw, lab, repo = (os.path.join(d, x) for x in ("raw", "lab", "repo")); [os.makedirs(x) for x in (raw, lab, repo + "/data/projlog", repo + "/scripts/proj", repo + "/scripts/predraft")]
        shutil.copy(ROOT / "scripts/proj/scorecard.py", repo + "/scripts/proj/"); [shutil.copy(ROOT / f"scripts/predraft/{x}.py", repo + "/scripts/predraft/") for x in ("wr_model", "mended", "seasons")]; shutil.copy(ROOT / "scripts/model_facts.py", repo + "/scripts/"); shutil.copy(ROOT / "model-facts.js", repo); G, A, Z, St = [], [], [], {}
        for y in range(2020, 2027):
            for w in weeks:
                o = list(rng.permutation(TEAMS)); lines = {}
                for h, a in zip(o[::2], o[1::2]):
                    sp, tot = round(rng.normal(0, 6), 1), round(rng.uniform(34, 56), 1); G.append(dict(season=y, game_type="REG", week=w, home_team=h, away_team=a, spread_line=sp, total_line=tot, home_score=20.0 if final or y < 2026 else np.nan)); lines[h], lines[a] = (tot + sp) / 2, (tot - sp) / 2
                    t = dict(tuesday=(sp, tot), noise=(float(rng.normal(0, 6)), float(rng.uniform(34, 56))))["tuesday" if tuesday else "noise"]; A.append(dict(season=y, week=w, home_team=h, away_team=a, day="tue", spread_line=t[0] + 0.5, total_line=t[1]))
                for t in TEAMS:
                    for i, p in enumerate(SHAPE):
                        v = BASE[p] + 2 * rng.uniform(-1, 1); act = max(0.0, v * (lines[t] / 22.5) + rng.normal(0, 1.5)); St.setdefault(y, []).append(dict(season_type="REG", week=w, team=t, position=p, fantasy_points_ppr=act))
                        if y >= 2022: Z.append({"season": y, "week": w, "team": t, "position": p, "player_id": f"{t}{i}", "sid": str(100 * TEAMS.index(t) + i), "ppr": act, "sl": v, "ours": v, "inc": v + 0.1, "has_ours": 1.0, L.MODEL: v, "onfield": True, "inpool": True})
        for y, x in St.items():
            if y < 2026: pd.DataFrame(x).to_csv(f"{raw}/stats_{y}.csv", index=False)
        Z = pd.DataFrame(Z); Z.to_pickle(lab + "/nocons.pkl"); Z.to_pickle(lab + "/stack.pkl"); G = pd.DataFrame(G); G.to_csv(raw + "/games.csv", index=False); open(raw + "/PRACTICE.txt", "w").close(); F = G[(G.season == 2026) & G.home_score.notna()]; pd.concat([F[["home_team", "week"]].set_axis(["team", "week"], axis=1), F[["away_team", "week"]].set_axis(["team", "week"], axis=1)]).to_csv(raw + "/stats_2026.csv", index=False); pd.DataFrame(A).to_csv(d + "/lines.csv", index=False)
        S = Z.rename(columns=dict(position="spos", team="steam"))[["season", "week", "sid", "spos", "steam"]].assign(s_pts_ppr=Z.sl, s_pass_int=0.0, s_int=np.nan, s_idp_int=np.nan, s_pass_yd=np.where(Z.position == "QB", Z.sl / 0.04, 0.0)); S.to_pickle(raw + "/sleeper_all.pkl")
        g = G[(G.season == 2026) & (G.week == 1)]; run = "2026-09-10T10:00Z"; g.assign(run=run)[["run", "season", "week", "home_team", "away_team", "spread_line", "total_line"]].to_csv(repo + "/data/lines-log.csv", index=False)
        z = Z[(Z.season == 2026) & (Z.week == 1)]; json.dump(dict(season=2026, week=1, blend=dict(QB=.6, RB=.25, WR=.3, TE=.45), snaps=[dict(run=run, teams=TEAMS, p={r.sid: [r.sl, None, r.sl, None, "Out" if r.sid == "3" else None, r.team, r.position] for r in z.itertuples()})]), open(repo + "/data/projlog/2026-w01.json", "w")); json.dump(dict(weeks={}), open(repo + "/data/proj-scorecard.json", "w"))
        return lab, raw, repo, d + "/lines.csv"

    def test_lines_that_tell_the_truth_pass_on_both(self):
        with tempfile.TemporaryDirectory() as d: (res, veto), t = quiet(L.score, *self.world(d, True))
        self.assertIn("VERDICT: PASS on both", t); self.assertIn("largest gap", t); self.assertIn("stamp: plan j7_lines_step", t); self.assertEqual(len(res), 2); self.assertEqual(len(veto), 3); self.assertIn("Weeks 16-18", t)
        self.assertLess(res["closing lines"]["hi"], 0)

    def test_useless_tuesday_lines_stop_it(self):
        with tempfile.TemporaryDirectory() as d: (res, _), t = quiet(L.score, *self.world(d, False))
        self.assertIn("VERDICT: NO PASS: Tuesday's lines", t); self.assertTrue(all(L.passes(res["closing lines"]).values())); self.assertNotIn("closing lines:", t.split("VERDICT")[1])

    def test_nothing_runs_before_the_season_is_final(self):
        real = L.step0; self.addCleanup(lambda: setattr(L, "step0", real)); L.step0 = lambda *a: self.fail("the guard let the lab through")
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as e: quiet(L.score, *self.world(d, True, final=False, weeks=(1,)))
            self.assertIn("isn't final", str(e.exception))


if __name__ == "__main__":
    unittest.main()
