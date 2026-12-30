"""The news watcher (scripts/news/watch.py) on made-up feeds, no network. python3 tests/news/test_watch.py"""
import csv, datetime as dt, json, os, re, subprocess, sys, tempfile, unittest
from unittest import mock
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, os.path.join(ROOT, "scripts", "news")); import watch as W
T0 = dt.datetime(2026, 12, 25, 18, 0, tzinfo=dt.timezone.utc); IDS = {"14503": "7569", "9455": "2133"}
item = lambda g, title, link="https://www.rotowire.com//football/player/nico-collins-14503", pub="Fri, 25 Dec 2026 9:58:00 AM PST": f"<item><guid>{g}</guid><title>{title}</title><link>{link}</link><pubDate>{pub}</pubDate><description>The note itself, which isn't kept.</description></item>"
feed = lambda *x: f"<?xml version='1.0'?><rss><channel>{''.join(x)}</channel></rss>".encode()


YML = os.path.join(ROOT, ".github", "workflows", "news.yml")


class Clock:
    def __init__(s): s.t = T0
    def now(s): return s.t
    def sleep(s, n): s.t += dt.timedelta(seconds=n)


def run(feeds, out=None, send=None, busy=1, clock=None, due=False):
    """one run over a list of feeds (an exception is raised), the last one repeated. busy=1: any new note makes it stay, so every feed is read"""
    out = out or tempfile.mkdtemp(); c = clock or Clock(); L = list(feeds); run.looks = 0
    def fetch():
        run.looks += 1; x = L.pop(0) if len(L) > 1 else L[0]
        if isinstance(x, Exception): raise x
        return x
    with mock.patch("builtins.print"), mock.patch.object(W, "BUSY", busy): code = W.watch(out, IDS, fetch, c.now, c.sleep, send, due)
    j = lambda f: json.load(open(os.path.join(out, f), encoding="utf-8")) if os.path.exists(os.path.join(out, f)) else None
    run.took = (c.now() - T0).total_seconds(); return code, j("news.json"), j("state.json"), out


class Feed(unittest.TestCase):
    def test_a_note(self):
        g, name, head, page, rw, pub = W.notes(feed(item("nfl1", "Nico Collins: Three catches in win")))[0]
        self.assertEqual((g, name, head, page, rw), ("nfl1", "Nico Collins", "Three catches in win", "nico-collins-14503", "14503"))

    def test_only_a_rotowire_player_page_counts(self):
        bad = ["https://evil.example/football/player/nico-collins-14503", "javascript:alert(1)", "https://www.rotowire.com/football/player/x\" onclick=1-14503", "https://www.rotowire.com.evil.example/football/player/a-1", "https://www.rotowire.com/football/team/hou-1", ""]
        for b in bad: self.assertEqual(W.notes(feed(item("g", "A: B", b.replace('"', "&quot;")))), [], b)
        self.assertEqual(W.notes(feed(item("g", "No headline here"), item("h", "Name: "))), [])

    def test_text_is_plain_and_short(self):
        n = W.notes(feed(item("g", "A B: Out\u202e with\u200b \n an &lt;img src=x&gt; injury " + "x" * 400)))[0]; self.assertLessEqual(len(n[2]), W.LONG); self.assertIn("Out with an <img src=x> injury", n[2])      # the page makes it safe; here it only has to be text

    def test_entities_are_refused(self):
        with self.assertRaises(ValueError): W.notes(b'<!DOCTYPE x [<!ENTITY a "b">]><rss/>')

    def test_time(self):
        self.assertEqual(W.when("Fri, 25 Dec 2026 9:58:00 AM PST", T0), dt.datetime(2026, 12, 25, 17, 58, tzinfo=dt.timezone.utc)); self.assertEqual(W.when("Thu, 1 Jul 2027 12:05:00 AM PDT", dt.datetime(2027, 7, 1, 8, tzinfo=dt.timezone.utc)), dt.datetime(2027, 7, 1, 7, 5, tzinfo=dt.timezone.utc))
        for p in ("", "yesterday", "Fri, 25 Dec 2026 9:58:00 AM XYZ", "Fri, 25 Dec 2026 11:58:00 PM PST", "Fri, 25 Dec 2020 9:58:00 AM PST"): self.assertEqual(W.when(p, T0), T0, p)      # not readable, ahead of the clock, years old


class Watch(unittest.TestCase):
    def test_saves_once_newest_first(self):
        a, b, c = item("1", "Nico Collins: Limited", pub="Fri, 25 Dec 2026 9:00:00 AM PST"), item("2", "Nico Collins: Out", pub="Fri, 25 Dec 2026 9:30:00 AM PST"), item("3", "Davante Adams: Back", "https://www.rotowire.com/football/player/davante-adams-9455", "Fri, 25 Dec 2026 9:59:00 AM PST")
        code, D, S, out = run([feed(b, a), feed(b, a), feed(c, b, a)]); self.assertEqual(code, 0); self.assertEqual([x[1] for x in D["p"]["7569"]["n"]], ["Out", "Limited"]); self.assertEqual(D["p"]["2133"]["r"], "davante-adams-9455"); self.assertEqual(D["at"], "2026-12-25T17:59Z"); self.assertEqual(sorted(S["seen"]), ["1", "2", "3"])
        rows = list(csv.reader(open(os.path.join(out, "log", "2026-12.csv"), encoding="utf-8"))); self.assertEqual([r[4] for r in rows], ["headline", "Limited", "Out", "Back"])
        code, D2, _, _ = run([feed(c, b, a)], out=out); self.assertEqual(D2, D); self.assertEqual(len(list(csv.reader(open(os.path.join(out, "log", "2026-12.csv"), encoding="utf-8")))), 4)      # the next run picks up where this one stopped
        self.assertNotIn("isn't kept", open(os.path.join(out, "news.json"), encoding="utf-8").read() + open(os.path.join(out, "log", "2026-12.csv"), encoding="utf-8").read())

    def test_a_player_sleeper_doesnt_match_is_only_in_the_log(self):
        _, D, S, out = run([feed(item("1", "New Guy: Signed", "https://www.rotowire.com/football/player/new-guy-99999"))]); self.assertEqual(D["p"], {}); self.assertIn("New Guy", open(os.path.join(out, "log", "2026-12.csv"), encoding="utf-8").read())

    def test_ten_a_player_and_a_year(self):
        D, S = {"v": 1, "since": "2026-12-24", "at": "", "p": {"1": {"r": "old-1", "n": [[W.mins(T0 - dt.timedelta(days=400)), "Old"]]}}}, {"seen": []}
        for k in range(14): W.add(D, S, [(str(k), "Nico Collins", f"Note {k}", "nico-collins-14503", "14503", "")], IDS, T0 + dt.timedelta(minutes=k))
        self.assertEqual([x[1] for x in D["p"]["7569"]["n"]], [f"Note {k}" for k in range(13, 3, -1)]); self.assertNotIn("1", D["p"])
        for k in range(W.SEEN + 50): W.add(D, S, [(f"s{k}", "X", "Y", "nico-collins-14503", "14503", "")], IDS, T0)
        self.assertEqual(len(S["seen"]), W.SEEN)

    def test_quiet_one_look_and_out(self):
        few = feed(item("1", "Nico Collins: Out"), item("2", "Nico Collins: In")); _, D, _, out = run([few], busy=W.BUSY); self.assertEqual((run.looks, run.took), (1, 0)); self.assertEqual(len(D["p"]["7569"]["n"]), 2)
        run([few], out=out, busy=W.BUSY); self.assertEqual((run.looks, run.took), (1, 0))

    def test_busy_it_stays_until_they_stop(self):
        n = [item(str(k), f"Nico Collins: Note {k}") for k in range(30)]; at = lambda k: feed(*n[max(0, k - 5):k][::-1]); _, D, S, _ = run([at(3), at(5), at(9), at(13)], busy=W.BUSY); self.assertEqual(len(S["seen"]), 13); self.assertEqual(run.took, 3 * W.EVERY + W.QUIET)      # the last new ones at the 4th look, then QUIET with none
        c = Clock(); k = iter(range(3, 10 ** 6, 2)); feeds = [feed(*[item(str(i), f"Nico Collins: Note {i}") for i in range(m, m - 3, -1)]) for m in (next(k) for _ in range(200))]; run(feeds, busy=W.BUSY, clock=c); self.assertEqual(run.took, W.LAST)      # never quiet: it leaves all the same
        self.assertLess(W.LAST / 60 + 10, int(re.search(r"timeout-minutes: (\d+)", open(YML, encoding="utf-8").read()).group(1)))

    def test_a_bad_answer_now_and_then(self):
        good = feed(item("1", "Nico Collins: Out"))
        for L in ([OSError("down"), good], [b"<html>", feed(), good]): code, D, _, _ = run(L, busy=W.BUSY); self.assertEqual((code, len(D["p"])), (0, 1))

    def test_a_feed_that_stays_silent(self):
        """it leaves after three tries and nothing turns red, until there has been no news for days: then once a day"""
        _, _, _, out = run([feed(item("1", "Nico Collins: Out"))], busy=W.BUSY)
        for x in (OSError("403"), feed(), b"not xml"): self.assertEqual(run([x], out=out)[0], 0); self.assertEqual(run.looks, 3)
        later = lambda **k: type("C", (Clock,), {"__init__": lambda s: setattr(s, "t", T0 + dt.timedelta(**k))})(); sent = []; send = lambda n: sent.append(n) or True
        self.assertEqual(run([OSError("403")], out=out, clock=later(days=4), send=send)[0], 1); self.assertEqual(sent, [0]); self.assertEqual(run([OSError("403")], out=out, clock=later(days=4, hours=2))[0], 0); self.assertEqual(run([OSError("403")], out=out, clock=later(days=5))[0], 1)
        self.assertEqual(run([feed(item("1", "Nico Collins: Out"))], out=out, clock=later(days=30))[0], 0)      # answers, nothing new: a quiet month isn't a fault

    def test_a_last_push_that_fails_is_said(self):
        code, *_ = run([feed(item("1", "Nico Collins: Out"))], busy=W.BUSY, send=lambda n: False); self.assertEqual(code, 1)

    def test_players_once_a_day(self):
        out = tempfile.mkdtemp(); raw = {str(i): {"rotowire_id": 5000 + i} for i in range(1500)}; raw["x"] = {}; n = []; f = lambda: n.append(1) or raw
        with mock.patch("builtins.print"):
            a = W.players(out, T0, f); self.assertEqual((len(a), a["5007"]), (1500, "7")); self.assertEqual(W.players(out, T0, f), a); self.assertEqual(len(n), 1); W.players(out, T0 + dt.timedelta(days=1), f); self.assertEqual(len(n), 2)
            def down(): raise OSError("down")
            self.assertEqual(W.players(out, T0 + dt.timedelta(days=2), down), a); self.assertEqual(W.players(out, T0 + dt.timedelta(days=2), lambda: {"1": {"rotowire_id": 1}}), a)
            with self.assertRaises(OSError): W.players(tempfile.mkdtemp(), T0, down)

    def test_what_didnt_push_goes_with_the_next(self):
        a, b = item("1", "Nico Collins: Out"), item("2", "Nico Collins: In"); sent = []
        def send(n): sent.append(n); return len(sent) > 1
        run([feed(a), feed(a), feed(b, a)], send=send); self.assertEqual(sent[:3], [1, 0, 1])      # refused; tried again though nothing was new; then the next note

    def test_a_new_days_list_is_saved_on_a_quiet_day(self):
        """(Gemini, Dec 29) nothing new in the feed: the list went with the runner, and every look of a quiet day fetched all of Sleeper's players again"""
        a = item("1", "Nico Collins: Out"); _, _, _, out = run([feed(a)], busy=W.BUSY); sent = []; run([feed(a)], out=out, busy=W.BUSY, send=lambda n: sent.append(n) or True); self.assertEqual(sent, [])
        run([feed(a)], out=out, busy=W.BUSY, send=lambda n: sent.append(n) or True, due=True); self.assertEqual(sent, [0])
        self.assertEqual(run([feed(a)], out=run([feed(a)], busy=W.BUSY)[3], busy=W.BUSY, due=True)[0], 0)   # (Dec 29, Fable) by hand, with nowhere to send it: not an error
        d = tempfile.mkdtemp(); raw = {str(i): {"rotowire_id": 5000 + i} for i in range(1500)}; self.assertEqual(W.listed(d), "")
        with mock.patch("builtins.print"): W.players(d, T0, lambda: raw); one = W.listed(d); W.players(d, T0, lambda: raw); self.assertEqual((one, W.listed(d)), (T0.strftime("%Y-%m-%d"),) * 2); W.players(d, T0 + dt.timedelta(days=1), lambda: raw); self.assertNotEqual(W.listed(d), one)
        src = open(W.__file__, encoding="utf-8").read(); self.assertIn("due=listed(OUT) != was", src); self.assertLess(src.index("was = listed(OUT)"), src.index("IDS = json.load(open(f"))

    def test_push_to_a_real_repo_that_moved(self):
        for k in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM"): p = mock.patch.dict(os.environ, {k: os.devnull}); p.start(); self.addCleanup(p.stop)      # no name set, as on GitHub's machine: catching up failed there (Dec 25)
        d = tempfile.mkdtemp(); sh = lambda *a, c=d: subprocess.run(a, cwd=c, check=True, capture_output=True, text=True).stdout; me = ["-c", "user.name=t", "-c", "user.email=t@t"]
        sh("git", "init", "-q", "--bare", "far"); sh("git", "clone", "-q", "far", "a"); A, B = os.path.join(d, "a"), os.path.join(d, "b"); open(os.path.join(A, "README.md"), "w").write("x"); sh("git", "checkout", "-q", "-b", "news-data", c=A); sh("git", "add", "-A", c=A); sh("git", *me, "commit", "-qm", "seed", c=A); sh("git", "push", "-q", "origin", "news-data", c=A); sh("git", "clone", "-q", "-b", "news-data", "far", "b")
        open(os.path.join(B, "other.txt"), "w").write("y"); sh("git", "add", "-A", c=B); sh("git", *me, "commit", "-qm", "someone else", c=B); sh("git", "push", "-q", "origin", "news-data", c=B)
        run([feed(item("1", "Nico Collins: Out"))], out=A, send=lambda n: W.push(A, n, 0)); log = sh("git", "log", "--format=%s", "news-data", c=os.path.join(d, "far")).split("\n"); self.assertIn("News: 1 new", log); self.assertIn("someone else", log); self.assertIn("Nico", sh("git", "show", "news-data:log/2026-12.csv", c=os.path.join(d, "far")))


class Workflow(unittest.TestCase):
    def test_it_writes_to_its_own_branch_only(self):
        y = open(os.path.join(ROOT, ".github", "workflows", "news.yml"), encoding="utf-8").read(); src = open(W.__file__, encoding="utf-8").read(); self.assertIn("ref: news-data", y); self.assertEqual(re.findall(r'"push", "-q", "origin", "([^"]+)"', src), ["HEAD:news-data"]); self.assertNotIn("HEAD:main", y + src)

    def test_one_at_a_time_and_none_that_starts_another(self):
        """(Gemini, Dec 25) two at once would save a note twice, and one that starts the next would run all day: GitHub's terms are against that, and every daily update here needs Actions"""
        y = open(YML, encoding="utf-8").read(); self.assertRegex(y, r"concurrency:\n  group: player-news\n  cancel-in-progress: false"); self.assertNotIn("gh workflow run", y); self.assertNotIn("actions: write", y)


if __name__ == "__main__": unittest.main(verbosity=1)
