"""Unit tests for the J7 betting-line grader and J13's confirm guard (staged Dec 18 2026)."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
J7 = load("j7", "scripts/backtests/jan_prework/j7_betting_line.py")


def wk(blend, tdg, ss_b=0.6, ss_t=0.6):
    pos = {p: {"blend": {"ss": ss_b, "ss_n": 100}, "blend_tdg": {"ss": ss_t, "ss_n": 100}, "blend_tdgm": {"ss": ss_t, "ss_n": 100}} for p in ("QB", "RB", "WR", "TE")}
    pos["ALL"] = {"n": 300, "blend": {"mae": blend}, "blend_tdg": {"mae": tdg}, "blend_tdgm": {"mae": tdg}}
    return {"status": "graded", "top_down_blend_test": {"final": pos}}


class TestJ7(unittest.TestCase):
    def card(self, weeks):
        return {"weeks": {f"2026-{w}": v for w, v in weeks.items()}}

    def test_moves_with_4_of_5_and_start_sit_not_worse(self):
        c = self.card({13: wk(4.2, 4.1), 14: wk(4.2, 4.1), 15: wk(4.2, 4.1), 16: wk(4.2, 4.1), 17: wk(4.2, 4.3)})
        V = J7.verdict(J7.week_rows(c, 2026)); self.assertTrue(V["ok"]); self.assertEqual(V["won"], 4)

    def test_stays_on_3_of_5_or_worse_start_sit(self):
        c = self.card({13: wk(4.2, 4.1), 14: wk(4.2, 4.1), 15: wk(4.2, 4.1), 16: wk(4.2, 4.3), 17: wk(4.2, 4.3)})
        self.assertFalse(J7.verdict(J7.week_rows(c, 2026))["ok"])
        c = self.card({w: wk(4.2, 4.1, 0.60, 0.59) for w in range(13, 18)})
        self.assertFalse(J7.verdict(J7.week_rows(c, 2026))["ok"])

    def test_missing_week_and_the_cutover_split(self):
        c = self.card({13: wk(4.2, 4.1), 14: wk(4.2, 4.1), 15: {"status": "waiting for final scores"}, 16: wk(4.2, 4.3), 17: wk(4.2, 4.3)})
        V = J7.verdict(J7.week_rows(c, 2026))
        self.assertFalse(V["ok"]); self.assertEqual(V["graded"], 4); self.assertTrue(V["disagree"])   # 13-15 better, 16-17 worse


class TestJ13Guard(unittest.TestCase):
    def test_confirm_waits_for_2026(self):
        d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "data", "stats")); os.makedirs(os.path.join(d, "scripts", "report"))
        try:
            json.dump({"final": False}, open(os.path.join(d, "data", "stats", "2026.json"), "w"))
            shutil.copy(os.path.join(ROOT, "scripts", "report", "write_column.py"), os.path.join(d, "scripts", "report", "write_column.py"))
            r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts/backtests/j13_rb_odds/j13.py"), d, os.path.join(d, "o.txt"), "--confirm"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertIn("waits for data/stats/2026.json", r.stderr)
        finally:
            shutil.rmtree(d)

    def test_candidate_frozen(self):
        C = json.load(open(os.path.join(ROOT, "scripts/backtests/j13_rb_odds/j13_candidate.json")))
        self.assertEqual(C["cols"], ["x1", "x2", "td"]); self.assertEqual(C["n"], 2178); self.assertGreater(C["w"][2], 0)


if __name__ == "__main__":
    unittest.main()


class TestJ5(unittest.TestCase):
    def test_first_snapshot_and_played_again(self):
        J5 = load("j5", "scripts/backtests/jan_prework/j5_injury_cuts.py")
        import pandas as pd
        d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "data", "pred-log"))
        cols = ["sleeper_id", "name", "pos", "value", "C", "R", "C_rule", "R_rule", "dynasty_rank", "redraft_rank"]
        for day, wk in (("2026-12-10", 14), ("2026-12-16", 15)):
            json.dump({"proj_season": 2026, "proj_week": wk, "fields": {"tags": cols}, "leagues": [{"key": "L1", "tags": [
                ["1", "A", "WR", 5000, "SELL", "BUY", "csell_ir", "rbuy_ir", 1, 1], ["2", "B", "RB", 4000, "SELL", "HOLD", "csell_ir", "", 2, 2],
                ["3", "C", "QB", 3000, "HOLD", "HOLD", "", "", 3, 3]]}]}, open(os.path.join(d, "data", "pred-log", day + ".json"), "w"))
        try:
            T = J5.tagged(os.path.join(d, "data", "pred-log"))
            self.assertEqual(sorted(zip(T.sid, T.rule, T.day)), [("1", "csell_ir", "2026-12-10"), ("1", "rbuy_ir", "2026-12-10"), ("2", "csell_ir", "2026-12-10")])
            st = os.path.join(d, "st.csv"); ids = os.path.join(d, "ids.csv")
            pd.DataFrame([dict(player_id="g1", week=16, season_type="REG"), dict(player_id="g2", week=13, season_type="REG")]).to_csv(st, index=False)
            pd.DataFrame([dict(gsis_id="g1", sleeper_id=1), dict(gsis_id="g2", sleeper_id=2)]).to_csv(ids, index=False)
            X = T[T.rule == "csell_ir"]
            self.assertEqual(dict(zip(X.sid, J5.played_after(X, st, ids))), {"1": 1, "2": 0})   # B's last game was before week 14
        finally:
            shutil.rmtree(d)
