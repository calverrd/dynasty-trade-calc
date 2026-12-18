"""Unit tests for scripts/backtests/j14_signals/audit.py (J14, built Dec 18 2026) on made-up logs."""
import importlib.util, json, math, os, shutil, subprocess, sys, tempfile, unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
spec = importlib.util.spec_from_file_location("j14", os.path.join(ROOT, "scripts/backtests/j14_signals/audit.py"))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)


def P(sid, pos, v, flags=(), cohort="veteran", name=None, **k):
    return dict(sid=sid, name=name or f"p{sid}", pos=pos, ktc_sf=v, fc_sf=v, flags=list(flags), cohort=cohort, **k)


def logs():
    day1 = [P("1", "WR", 1000, ["SELL NOW"]), P("2", "WR", 1100), P("3", "WR", 900), P("4", "WR", 1300), P("5", "WR", 2000),
            P("6", "WR", 1000, cohort="rookie"), P(None, "TE", None, ["MISSED TIME"], cohort="rookie", name="No Id")]
    day2 = [P("1", "WR", 800, ["SELL NOW"]), P("2", "WR", 1100), P("3", "WR", 990), P("4", "WR", 1170), P("5", "WR", 2000),
            P("6", "WR", 500, cohort="rookie"), P(None, "TE", None, ["MISSED TIME"], cohort="rookie", name="No Id")]
    return [dict(date="2026-12-12", log_schema=3, players=day1), dict(date="2026-12-13", log_schema=3, players=day2)]


class TestAudit(unittest.TestCase):
    def test_relative_change_against_peers(self):
        L = logs(); first, days = A.first_flags(L)
        self.assertEqual(set(first), {("1", "SELL NOW"), ("name:No Id", "MISSED TIME")})
        R = A.value_rows(L, first, "ktc_sf").set_index("flag")
        r = R.loc["SELL NOW"]
        # peers: 2 (1100), 3 (900), 4 (1300) are within 35% of 1000; 5 (2000) isn't; 6 is a rookie
        self.assertEqual(r.peers, 3)
        self.assertAlmostEqual(r.rel, math.log(0.8) - float(np.median([math.log(1.0), math.log(1.1), math.log(0.9)])))
        self.assertEqual(R.loc["MISSED TIME"].status, "no first value")

    def test_too_few_peers_and_a_player_gone_at_end(self):
        L = logs(); L[0]["players"] = [p for p in L[0]["players"] if p["sid"] not in ("3", "4")]
        R = A.value_rows(L, A.first_flags(L)[0], "ktc_sf").set_index("flag")
        self.assertEqual(R.loc["SELL NOW"].status, "1 peers")
        L = logs(); L[1]["players"] = [p for p in L[1]["players"] if p["sid"] != "1"]
        R = A.value_rows(L, A.first_flags(L)[0], "ktc_sf").set_index("flag")
        self.assertEqual(R.loc["SELL NOW"].status, "no value at END")

    def test_fallback_window_widens_the_peers(self):
        L = logs(); L[0]["players"][3]["ktc_sf"] = 1450; L[1]["players"][3]["ktc_sf"] = 1450       # 45% away: out at 35%, in at 50%
        L[0]["players"] = [p for p in L[0]["players"] if p["sid"] != "3"]
        first = A.first_flags(L)[0]
        self.assertEqual(A.value_rows(L, first, "ktc_sf").set_index("flag").loc["SELL NOW"].status, "1 peers")
        self.assertEqual(A.value_rows(L, first, "ktc_sf", A.FALLBACK).set_index("flag").loc["SELL NOW"].status, "2 peers")   # 2 and 4
        self.assertEqual(A.FALLBACK, 0.50)

    def test_integrity_catches_problems(self):
        L = logs(); notes, bad = A.integrity(L); self.assertEqual(bad, 0)
        L[1]["players"].append(P("2", "WR", 1100)); L[1]["players"].append(P("9", "WR", -5, ["SELL LATER"]))
        notes, bad = A.integrity(L); self.assertEqual(bad, 4)            # id twice, unknown flag, two non-positive values (KTC, FC)

    def test_field_counts_last_season_rows_from_schema_3_only(self):
        L = logs()
        L[0]["players"][1]["sell"] = {"last": True, "repeat12_odds": 30, "season": 2025}
        L.insert(0, dict(date="2026-12-10", log_schema=2, sources={"signals_season": 2026}, players=[P("2", "WR", 1100, sell={"season": 2025, "repeat12_odds": 30})]))
        out, R = A.field(L, None, None)
        self.assertEqual(len(R), 1); self.assertIn("schema 2 player-days derived as last-season (counted, not graded): 1", out[0])

    def test_dry_run_withholds_values(self):
        d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "data", "signal-log"))
        for x in logs():
            json.dump(x, open(os.path.join(d, "data", "signal-log", x["date"] + ".json"), "w"))
        try:
            r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts/backtests/j14_signals/audit.py"), d, os.path.join(d, "o.txt"), "--end", "2026-12-13"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("DRY RUN", r.stdout); self.assertIn("values withheld", r.stdout); self.assertNotIn("relative change -", r.stdout)
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
