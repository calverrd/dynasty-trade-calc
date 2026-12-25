"""The prop logger's run times (.github/workflows/propslog.yml) against real kickoffs. No network.

Run by hand after changing a cron line: python -m unittest discover -s tests/proj -p "test_props_schedule.py"
It isn't a step of the logger's own workflow: a late schedule change should never stop the props being saved.
"""
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "proj"))
import fetch_props as fp  # noqa: E402

ET, UTC = ZoneInfo("America/New_York"), timezone.utc
LATE = timedelta(minutes=100)   # GitHub's latest start on these jobs was 75 minutes (Dec 13-24 2026), plus a margin
SAME_DAY = timedelta(hours=12)  # a run counts for a game when it comes this close before kickoff

# Eastern kickoffs, nflverse games.csv. Every regular-season Thursday afternoon and Friday game since 2020 ...
HOLIDAY = """2020-11-26 12:30|2020-11-26 16:30|2020-12-25 16:30|2021-11-25 12:30|2021-11-25 16:30|2022-11-24 12:30|2022-11-24 16:30
2023-11-23 12:30|2023-11-23 16:30|2023-11-24 15:00|2024-09-06 20:15|2024-11-28 12:30|2024-11-28 16:30|2024-11-29 15:00
2025-09-05 20:00|2025-11-27 13:00|2025-11-27 16:30|2025-11-28 15:00|2025-12-25 13:00|2025-12-25 16:30|2026-11-26 13:00
2026-11-26 16:30|2026-11-27 15:00|2026-12-25 13:00|2026-12-25 16:30|2026-12-25 20:15""".replace("\n", "|").split("|")
# ... and every Thursday night of 2026
NIGHTS = """2026-09-10 20:35|2026-09-17 20:15|2026-09-24 20:15|2026-10-01 20:15|2026-10-08 20:15|2026-10-15 20:15|2026-10-22 20:15
2026-10-29 20:15|2026-11-05 20:15|2026-11-12 20:15|2026-11-19 20:15|2026-11-26 20:20|2026-12-03 20:15|2026-12-10 20:15
2026-12-17 20:15|2026-12-24 20:15|2026-12-31 20:15""".replace("\n", "|").split("|")
KICKOFFS = [datetime.strptime(k, "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(UTC) for k in HOLIDAY + NIGHTS]


def crons(text):
    return re.findall(r'^\s*- cron: "([^"]+)"', text, flags=re.M)


def field(spec, lo, hi):
    out = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out |= set(range(lo, hi + 1)) if part == "*" else set(range(int(a), int(b or a) + 1))
    return out


def fires(cron, start, end):
    """Every time a cron line fires from start to end. The day of the month has to be *: with both days set, cron takes either."""
    mi, h, dom, mon, dow = cron.split()
    assert dom == "*", cron
    months, days = field(mon, 1, 12), field(dow, 0, 6)
    t, out = start.replace(hour=int(h), minute=int(mi), second=0, microsecond=0), []
    while t <= end:
        if t >= start and t.month in months and (t.weekday() + 1) % 7 in days:
            out.append(t)
        t += timedelta(days=1)
    return out


def missed(lines, late):
    """Kickoffs with no run in the 12 hours before them, when every run starts `late`."""
    return [k for k in KICKOFFS if not any(k - SAME_DAY <= t + late < k for c in lines for t in fires(c, k - timedelta(days=2), k))]


LINES = crons((REPO / ".github" / "workflows" / "propslog.yml").read_text(encoding="utf-8"))
ADDED = [c for c in LINES if c.split()[4] in ("4", "5")]


class Schedule(unittest.TestCase):
    def test_every_thursday_and_friday_kickoff_has_a_run_that_day(self):
        for late in (timedelta(0), LATE):
            self.assertEqual(missed(LINES, late), [], f"runs starting {late} late")

    def test_the_weekend_lines_alone_miss_them_all(self):
        self.assertEqual(len(missed([c for c in LINES if c not in ADDED], timedelta(0))), len(KICKOFFS))

    def test_every_added_line_is_needed(self):
        self.assertEqual(len(ADDED), 3)
        for c in ADDED:
            self.assertTrue(missed([x for x in LINES if x != c], timedelta(0)), f"{c} covers nothing the others don't")

    def test_weekend_lines_keep_their_times_in_the_season(self):
        for c in ("0 18 * 1,9-12 6", "0 15 * 1,9-12 0", "30 16 * 1,9-12 0"):
            self.assertIn(c, LINES)

    def test_nothing_runs_from_february_to_august(self):
        """(Dec 24) The weekend lines ran all year: three empty runs a week, each filed under the last week of the season."""
        self.assertEqual([t for c in LINES for t in fires(c, datetime(2027, 2, 1, tzinfo=UTC), datetime(2027, 8, 31, tzinfo=UTC))], [])

    def test_a_weeks_runs_fit_the_file(self):
        for y in range(2020, 2027):
            d = datetime(y, 9, 1, tzinfo=UTC)
            while d < datetime(y + 1, 2, 1, tzinfo=UTC):
                n = sum(len(fires(c, d, d + timedelta(days=7) - timedelta(seconds=1))) for c in LINES)
                self.assertLessEqual(n, fp.MAX_RUNS, d)
                d += timedelta(days=1)

    def test_january_adds_nothing(self):
        """After Week 18 a Thursday or Friday run would file playoff games under Week 18."""
        jan = [t for c in ADDED for t in fires(c, datetime(2027, 1, 1, tzinfo=UTC), datetime(2027, 8, 31, tzinfo=UTC))]
        self.assertEqual(jan, [])


if __name__ == "__main__":
    unittest.main()
