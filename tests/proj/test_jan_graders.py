"""Unit tests for the January 10 grading harnesses (scripts/backtests/jan_grade/): synthetic weeks, plus the
cross-seam cases (CLAUDE.md rule 4): a props game pulled after kickoff, a projection snapshot taken after kickoff,
an Out player, a week not final, box scores missing a team, a failed or late weather forecast."""
import gzip, importlib.util, json, os, shutil, sys, tempfile, unittest

import numpy as np
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
GP = load("grade_props", "scripts/backtests/jan_grade/grade_props.py")
GR = load("grade_rain", "scripts/backtests/jan_grade/grade_rain.py")
PI = GP.load_pi(REPO)


def am(p):   # fair American odds for probability p
    return round(-100 * p / (1 - p)) if p >= 0.5 else round(100 * (1 - p) / p)


class Fixture:
    """Two games in Week 15 (AAA @ BBB Sunday 1pm ET, CCC @ DDD Sunday 4:25pm ET); one WR per team plus one QB."""
    def __init__(self):
        self.repo, self.raw = tempfile.mkdtemp(), tempfile.mkdtemp()
        for d in ("projlog", "propslog", "weatherlog"):
            os.makedirs(os.path.join(self.repo, "data", d))
        os.makedirs(os.path.join(self.raw, "ecr"))
        self.players = [  # sid, gsis, fp, name, pos, team, actual
            ("1", "00-1", "901", "Alpha One", "WR", "AAA", 15.0), ("2", "00-2", "902", "Bravo Two", "WR", "BBB", 8.0),
            ("3", "00-3", "903", "Charlie Three", "WR", "CCC", 12.0), ("4", "00-4", "904", "Delta Four", "WR", "DDD", 3.0),
            ("5", "00-5", "905", "Echo Five", "QB", "AAA", 20.0), ("6", "00-6", "906", "Fox Six", "WR", "AAA", 0.0)]
        pd.DataFrame([dict(gsis_id=g, sleeper_id=s, fantasypros_id=f, name=n, merge_name=n.lower(), position=p, team=t) for s, g, f, n, p, t, _ in self.players]
                     ).to_csv(os.path.join(self.raw, "db_playerids.csv"), index=False)
        json.dump({"p": {}}, open(os.path.join(self.repo, "data", "sleeper-names.json"), "w"))
        self.games(final=True)
        self.stats(drop_team=None)
        for y in (2023, 2024, 2025):
            pd.DataFrame([dict(season=y, week=w, season_type="REG", position=p, fantasy_points_ppr=float(20 - i)) for w in (1, 2) for p in GP.POS for i in range(40)]
                         ).to_csv(os.path.join(self.raw, f"stats_{y}.csv"), index=False)

    def games(self, final):
        pd.DataFrame([dict(game_id="g1", season=2026, week=15, game_type="REG", gameday="2026-12-20", gametime="13:00", home_team="BBB", away_team="AAA", home_score=20 if final else None),
                      dict(game_id="g2", season=2026, week=15, game_type="REG", gameday="2026-12-20", gametime="16:25", home_team="DDD", away_team="CCC", home_score=17 if final else None)]
                     ).to_csv(os.path.join(self.raw, "games.csv"), index=False)

    def stats(self, drop_team):
        pd.DataFrame([dict(player_id=g, season=2026, week=15, season_type="REG", team=t, position=p, fantasy_points_ppr=a)
                      for s, g, f, n, p, t, a in self.players if t != drop_team]).to_csv(os.path.join(self.raw, "stats_2026.csv"), index=False)

    def projlog(self, late_run_for_g2=False):
        early = {s: [a + 1.0, None, a - 1.0, None, "Out" if s == "6" else "", t, p] for s, g, f, n, p, t, a in self.players}
        snaps = [{"run": "2026-12-20T15:00Z", "p": early}]
        if late_run_for_g2:   # 19:00Z: after g1's kickoff (18:00Z), before g2's (21:25Z); then a run after both kicked off
            snaps.append({"run": "2026-12-20T19:00Z", "p": {s: [v[0] + 5, None, v[2] + 5, None, v[4], v[5], v[6]] for s, v in early.items()}})
            snaps.append({"run": "2026-12-20T23:00Z", "p": {s: [99.0, None, 99.0, None, v[4], v[5], v[6]] for s, v in early.items()}})
        json.dump({"season": 2026, "week": 15, "blend": {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}, "snaps": snaps},
                  open(os.path.join(self.repo, "data", "projlog", "2026-w15.json"), "w"))

    def propslog(self, g2_late=False):
        def rows(name, pos):
            if pos == "WR":
                return [[name, "bk", "player_receptions", 4.5, am(0.5), am(0.5)], [name, "bk", "player_reception_yds", 60.5, am(0.5), am(0.5)],
                        [name, "bk", "player_anytime_td", None, am(0.3), None]]
            return [[name, "bk", "player_pass_yds", 250.5, am(0.5), am(0.5)], [name, "bk", "player_pass_tds", 1.5, am(0.5), am(0.5)],
                    [name, "bk", "player_pass_interceptions", 0.5, am(0.5), am(0.5)]]
        g = {}
        for gid, teams, ko, pulled in (("g1", ("AAA", "BBB"), "2026-12-20T18:00:00Z", "2026-12-19T12:00:00+00:00"),
                                       ("g2", ("CCC", "DDD"), "2026-12-20T21:25:00Z", "2026-12-20T22:00:00+00:00" if g2_late else "2026-12-19T12:00:00+00:00")):
            g[gid] = {"commence_time": ko, "pulled_at": pulled, "rows": [r for s, _, _, n, p, t, _ in self.players if t in teams for r in rows(n, p)]}
        with gzip.open(os.path.join(self.repo, "data", "propslog", "2026-w15.json.gz"), "wt") as f:
            json.dump({"season": 2026, "week": 15, "cols": ["player", "book", "market", "point", "over", "under"], "games": g}, f)

    def ecr(self):
        cols = ["pos", "team", "name", "fp_id", "rank", "ecr", "sd", "best", "worst", "proj_pts"]
        rows = {f"{p}|{f}": [p, t, n, f, 1, 1.0, 0, 1, 1, a] for s, g, f, n, p, t, a in self.players}
        json.dump({"season": 2026, "week": 15, "cols_logged": cols, "rows": rows}, open(os.path.join(self.raw, "ecr", "2026-w15.json"), "w"))

    def close(self):
        shutil.rmtree(self.repo, ignore_errors=True); shutil.rmtree(self.raw, ignore_errors=True)


class TestGradeProps(unittest.TestCase):
    def setUp(self):
        self.F = Fixture(); self.F.projlog(); self.F.propslog(); self.F.ecr()

    def tearDown(self):
        self.F.close()

    def rows(self):
        return GP.build_rows(self.F.repo, self.F.raw, 2026, [15], PI)

    def test_sources_lined_up(self):
        D, notes = self.rows()
        self.assertEqual(sorted(D.sid), ["1", "2", "3", "4", "5"])            # sid 6 is Out in the snapshot: dropped
        r = D.set_index("sid").loc["1"]
        self.assertEqual((r.ours, r.sleeper, r.actual, r.ecr), (16.0, 14.0, 15.0, 15.0))
        self.assertAlmostEqual(r.blend, 14.0 + 0.3 * 2.0)
        self.assertTrue(D.props.notna().all())                                  # every player priced in his core markets
        self.assertEqual(notes[15]["games_after_kickoff"], 0)

    def test_props_pulled_after_kickoff_are_dropped(self):
        self.F.propslog(g2_late=True)
        D, notes = self.rows()
        self.assertEqual(notes[15]["games_after_kickoff"], 1)
        self.assertTrue(D[D.team.isin(["CCC", "DDD"])].props.isna().all())
        self.assertTrue(D[D.team.isin(["AAA", "BBB"])].props.notna().all())

    def test_last_snapshot_before_each_teams_kickoff(self):
        self.F.projlog(late_run_for_g2=True)
        D, _ = self.rows(); D = D.set_index("sid")
        self.assertEqual(D.loc["1", "ours"], 16.0)          # g1 kicked off at 18:00Z: the 15:00Z snapshot
        self.assertEqual(D.loc["3", "ours"], 13.0 + 5)      # g2 at 21:25Z: the 19:00Z one, never the 23:00Z one
        self.assertFalse((D.ours == 99.0).any())

    def test_week_not_final_or_box_scores_missing(self):
        self.F.games(final=False)
        D, notes = self.rows(); self.assertTrue(D.empty); self.assertEqual(notes[15], "not final")
        self.F.games(final=True); self.F.stats(drop_team="DDD")
        D, notes = self.rows(); self.assertTrue(D.empty); self.assertEqual(notes[15], "box scores incomplete")

    def test_missing_props_and_ecr_files(self):
        os.remove(os.path.join(self.F.repo, "data", "propslog", "2026-w15.json.gz"))
        os.remove(os.path.join(self.F.raw, "ecr", "2026-w15.json"))
        D, notes = self.rows()
        self.assertEqual(len(D), 5); self.assertTrue(D.props.isna().all() and D.ecr.isna().all()); self.assertFalse(notes[15]["file"])

    def test_report_runs_end_to_end(self):
        D, notes = self.rows()
        txt = GP.report(D, notes, GP.slot_points(self.F.raw, 2026), 2026, [15])
        self.assertIn("## props vs blend (5 common rows)", txt); self.assertIn("## blend vs ecr (5 common rows)", txt)


class TestGradePropsMath(unittest.TestCase):
    def synth(self, n_weeks=4, n=40, seed=3):
        rng = np.random.default_rng(seed); out = []
        for wk in range(15, 15 + n_weeks):
            for i in range(n):
                a = float(rng.uniform(0, 30))
                out.append(dict(week=wk, pos="WR", sid=f"{wk}-{i}", game=f"g{i % 8}", actual=a, ours=a + rng.normal(0, 3),
                                sleeper=a + rng.normal(0, 3), props=a - 1.0, blend=a, ecr=a + 2))
        return pd.DataFrame(out)

    def test_calibration_removes_a_constant_bias_out_of_sample(self):
        D = GP.add_calibrated(self.synth())
        self.assertLess((D.props_cal - D.actual).abs().max(), 1e-6)            # actual = props + 1 in every other week
        self.assertTrue(D.mix3_fit.notna().all()); self.assertTrue(np.allclose(D.mix3_eq, (D.ours + D.sleeper + D.props) / 3))

    def test_calibration_is_leave_one_week_out(self):   # a week with a different bias isn't fit on itself
        D = self.synth(); D.loc[D.week == 18, "props"] = D.loc[D.week == 18, "actual"] - 5.0
        D = GP.add_calibrated(D)
        self.assertGreater((D[D.week == 18].props_cal - D[D.week == 18].actual).abs().mean(), 3.0)

    def test_perfect_source_scores_perfectly(self):
        D = self.synth(n=40); sl = {"WR": np.linspace(30, 0, 60)}
        m = GP.measures(D, "blend", sl)
        self.assertEqual(m["mae"], 0.0); self.assertAlmostEqual(m["rho"], 1.0); self.assertEqual(m["gap"], 0.0)
        best = np.mean([g.nlargest(12, "actual").actual.mean() for _, g in D.groupby("week")])
        self.assertAlmostEqual(m["top12"], best)
        self.assertGreater(GP.measures(D, "ours", sl)["gap"], 0)               # non-degenerate: a noisy source has a gap

    def test_bootstrap_sign(self):
        D = self.synth(); dm, lo, hi = GP.boot_diff(D, "blend", "ours", np.random.default_rng(1))
        self.assertLess(dm, 0); self.assertLess(hi, 0)


class TestGradeRain(unittest.TestCase):
    def doc(self):
        g = {"A@B": dict(home="B", away="A", status="ok", lead_hours=3.0, rain_light=1.0, rain_heavy=0.0),
             "C@D": dict(home="D", away="C", status="ok", lead_hours=30.0, rain_light=0.0, rain_heavy=1.0),
             "E@F": dict(home="F", away="E", status="ok", lead_hours=10.0, rain_light=0.0, rain_heavy=0.0),
             "G@H": dict(home="H", away="G", status="failed: timeout", lead_hours=5.0, rain_light=1.0, rain_heavy=0.0),
             "I@J": dict(home="J", away="I", status="ok", lead_hours=-1.0, rain_light=1.0, rain_heavy=0.0)}
        wr = [["p1", "a", "A", 10.0, 9.0], ["p2", "c", "C", 10.0, 8.6], ["p3", "e", "E", 10.0, 10.0], ["p4", "g", "G", 10.0, 9.0],
              ["p5", "i", "I", 10.0, 9.0], ["p6", "b", "B", 10.0, 9.0]]
        return {"season": 2026, "week": 15, "games": g, "wr_cols": ["player_id", "name", "team", "base", "with_rain"], "wr": wr}

    def test_rows_and_skips(self):
        R, skip = GR.week_rows(self.doc(), {"p1": 8.0, "p2": 7.0, "p3": 12.0, "p4": 1.0, "p5": 1.0})
        self.assertEqual({r["pid"]: (r["rain"], r["lead"]) for r in R}, {"p1": ("light", "< 6 h"), "p2": ("heavy", "24 h +"), "p3": ("dry", "6-24 h")})
        self.assertEqual(skip, dict(failed=1, after_kickoff=1, no_box_score=1))   # G@H failed, I@J after kickoff, p6 no box score

    def test_summary_and_completeness(self):
        R, _ = GR.week_rows(self.doc(), {"p1": 8.0, "p2": 7.0, "p3": 12.0})
        txt = "\n".join(GR.summarise(pd.DataFrame(R), np.random.default_rng(0)))
        self.assertIn("light  < 6 h", txt); self.assertIn("-1.000", txt)          # p1: |9 - 8| - |10 - 8| = -1
        raw = tempfile.mkdtemp()
        try:
            pd.DataFrame([dict(player_id="p1", season=2026, week=15, season_type="REG", team="A", fantasy_points_ppr=8.0)]).to_csv(os.path.join(raw, "stats_2026.csv"), index=False)
            self.assertIsNone(GR.load_actuals(raw, 2026, 15, {"A", "B"}))         # B has no box score yet
            self.assertEqual(GR.load_actuals(raw, 2026, 15, {"A"}), {"p1": 8.0})
        finally:
            shutil.rmtree(raw)


if __name__ == "__main__":
    unittest.main()
