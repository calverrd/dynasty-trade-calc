"""Offline test of scripts/proj/odds_horizon_check.py. python -m unittest discover -s tests/proj -p "test_odds_horizon.py" """
import os, sys, unittest
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts/proj"))
import odds_horizon_check as H
U = timezone.utc; NOW = datetime(2026, 12, 22, 15, tzinfo=U)   # a Tuesday
def ev(t, *books):
    mk = lambda ks: [{"key": k, "outcomes": [{"name": "x", "price": -110, "point": 987.5}]} for k in ks]
    return {"commence_time": t, "bookmakers": [{"key": str(i), "markets": mk(b)} for i, b in enumerate(books)]}
EV = [ev("2026-12-22T01:15:00Z", ["spreads", "totals"]),   # already played
      ev("2026-12-25T18:00:00Z", ["spreads", "totals"], ["spreads", "totals"]), ev("2026-12-29T01:15:00Z", ["spreads"]),   # Monday night: still this week
      ev("2027-01-03T18:00:00Z", ["spreads", "totals"]), ev("2027-01-10T18:00:00Z")]
def fake(odds=(EV, "498", None), past=({"data": EV}, "497", None)):
    return lambda path, **q: past if "historical" in path else odds
class T(unittest.TestCase):
    def test_week_start(self):
        self.assertEqual(H.week_start(datetime(2026, 12, 22, 2, 30, tzinfo=U)).day, 15)   # Monday evening in the US: still last week
        self.assertEqual(H.week_start(NOW).day, 22); self.assertEqual(H.week_start(datetime(2026, 12, 28, 23, tzinfo=U)).day, 22)
    def test_counts(self):
        L, good = H.report(fake(), NOW); t = "\n".join(L); self.assertTrue(good)
        for row in ("| 0 | 2 | 1 | 1 |", "| 1 | 1 | 1 | 1 |", "| 2 | 1 | 0 | 0 |", "| 2025-10-14 | 0 | 0 | 0 | 0 | 5 |", "Credits left this month: 497"): self.assertIn(row, t)
    def test_no_line_is_printed(self): self.assertNotIn("987", "\n".join(H.report(fake(), NOW)[0]))
    def test_bad_key(self):
        L, good = H.report(fake(odds=(None, None, "HTTP 401 INVALID_KEY")), NOW); self.assertFalse(good); self.assertIn("401", "\n".join(L))
    def test_past_dates_refused(self):   # not on the free plan: said so per date, and today's half still shows
        L, good = H.report(fake(past=(None, None, "HTTP 401 X")), NOW); t = "\n".join(L); self.assertTrue(good); self.assertIn("| 2020-10-13 | HTTP 401 X |", t); self.assertIn("| 1 | 1 | 1 | 1 |", t)
    def test_empty(self): self.assertIn("| none | 0 | 0 | 0 |", H.report(fake(odds=([], "500", None)), NOW)[0])
    def test_key_never_in_an_error(self):
        os.environ["ODDS_API_KEY"] = "SECRETKEY"; o = H.urllib.request.urlopen
        def boom(u, timeout): raise H.urllib.error.HTTPError(u, 401, "no", {}, None)
        H.urllib.request.urlopen = boom
        try: self.assertNotIn("SECRETKEY", str(H.call("/x")))
        finally: H.urllib.request.urlopen = o
if __name__ == "__main__": unittest.main()
