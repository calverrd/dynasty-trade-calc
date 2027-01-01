"""Offline tests for the three January labs of Dec 23 2026 (scripts/backtests/j33_rookie_order, j34_line_days, j39_neutral) and their season guard. Made-up data: nothing real is scored.
Run: python3 -m unittest discover -s tests/proj -p "test_jan_labs.py" -v"""
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

BT = Path(__file__).resolve().parents[2] / "scripts" / "backtests"; sys.path.insert(0, str(BT)); sys.path.insert(0, str(BT / "j39_neutral"))


def load(name, path):
    s = importlib.util.spec_from_file_location(name, BT / path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


guard, neutral, L39 = load("season_final", "season_final.py"), load("neutral", "j39_neutral/neutral.py"), load("lab39", "j39_neutral/lab.py")
asof, L34 = load("lines_asof", "j34_line_days/lines_asof.py"), load("lab34", "j34_line_days/lab.py")
F33, L33 = load("fetch_drafts", "j33_rookie_order/fetch_drafts.py"), load("lab33", "j33_rookie_order/lab.py")


class Guard(unittest.TestCase):
    def games(self, last):
        return pd.DataFrame(dict(game_type=["REG", "REG", "WC"], season=[2026, 2026, 2026], home_score=[20.0, last, np.nan]))

    def test_final_only_when_every_regular_season_game_has_a_score(self):
        whole = pd.concat([self.games(17.0)[:1]] * 271 + [self.games(17.0)[1:]]); self.assertEqual((whole.game_type == "REG").sum(), 272); self.assertTrue(guard.is_final(whole)); self.assertFalse(guard.is_final(pd.concat([whole, self.games(np.nan)[1:2]])))
        self.assertFalse(guard.is_final(whole.assign(season=2025)))   # last year's finished file isn't this season
        self.assertFalse(guard.is_final(whole[1:]))      # (Dec 31, Fable) a schedule that leaves its unplayed games out
        self.assertTrue(guard.is_final(self.games(17.0), made=True)); self.assertFalse(guard.is_final(self.games(np.nan), made=True)); self.assertTrue(guard.is_final(whole[1:].assign(season=2022), 2022)); self.assertTrue(guard.is_final(whole[16:].assign(season=2020), 2020)); self.assertFalse(guard.is_final(whole[17:].assign(season=2020), 2020))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "games.csv"); whole[1:].assign(week=1, home_team="A", away_team="B").to_csv(p, index=False)
            with self.assertRaises(SystemExit) as e: guard.require_final(p, ())
            self.assertIn("doesn't list every game", str(e.exception)); open(os.path.join(d, "PRACTICE.txt"), "w").close(); guard.require_final(p, ())

    def test_the_files_have_to_hold_every_game(self):   # (Dec 30, Fable) the lab folders on this Mac were cut to Week 15 by hand
        g = pd.DataFrame(dict(game_type=["REG", "REG", "WC", "REG"], season=[2026, 2026, 2026, 2025], week=[1, 2, 19, 5], home_team=["LA", "BUF", "BUF", "NYJ"], away_team=["BUF", "NYJ", "LA", "BUF"], home_score=[20.0, 17.0, np.nan, 3.0]))
        whole = pd.DataFrame(dict(team=["LA", "BUF", "BUF", "NYJ", None], week=[1, 1, 2, 2, 2]))
        self.assertEqual(guard.played(g), {("LAR", 1), ("BUF", 1), ("BUF", 2), ("NYJ", 2)})
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "PRACTICE.txt"), "w").close(); p = os.path.join(d, "games.csv"); g.to_csv(p, index=False); go = lambda need=(), **k: guard.require_final(p, need, **k); go()   # a lab that reads no season file there
            for f, c in {**guard.FILES, **guard.WEEKLY}.items():
                with self.assertRaises(SystemExit) as e: go((f,))      # (Dec 30, Fable) a file the lab reads and the folder lacks: it used to pass
                self.assertIn(f"{f}_2026.csv isn't in", str(e.exception)); x = os.path.join(d, f"{f}_2026.csv"); whole.rename(columns=dict(team=c)).to_csv(x, index=False); go((f,))
                for cut, say in ((whole[whole.week < 2], "2 of 4 team games (BUF Week 2, NYJ Week 2)"), (whole[whole.team != "NYJ"], "1 of 4 team games (NYJ Week 2)"), (whole[:0], "4 of 4")):
                    cut.rename(columns=dict(team=c)).to_csv(x, index=False)
                    if f in guard.WEEKLY and say.startswith("1 of"): go((f,)); continue      # a team with nobody hurt isn't a hole
                    with self.assertRaises(SystemExit) as e: go((f,))
                    self.assertIn(f"{f}_2026.csv has nothing for {say}", str(e.exception)); go()      # and a lab that doesn't read it isn't stopped by it
                whole.rename(columns=dict(team=c)).to_csv(x, index=False)
            with self.assertRaises(ValueError): go(("weekly",))      # a name the guard doesn't know: it says so, it doesn't pass it over
            go(("nfl_week|stats",)); os.remove(os.path.join(d, "nfl_week_2026.csv")); go(("nfl_week|stats",)); os.remove(os.path.join(d, "stats_2026.csv"))
            with self.assertRaises(SystemExit) as e: go(("nfl_week|stats",))
            self.assertIn("nfl_week_2026.csv or stats_2026.csv isn't in", str(e.exception))
            os.makedirs(os.path.join(d, "data", "stats")); s = os.path.join(d, "data", "stats", "2026.json")
            for rows, bad in (([[1, "LAR"], [1, "BUF"], [2, "BUF"], [2, "NYJ"]], ""), ([[1, "LAR"], [1, "BUF"], [2, "BUF"]], "data/stats/2026.json has nothing for 1 of 4 team games (NYJ Week 2)")):
                with open(s, "w") as h: json.dump(dict(cols=["w", "tm"], players=dict(a=dict(rows=rows[:2]), b=dict(rows=rows[2:]))), h)
                if not bad: go(repo=d)
                else:
                    with self.assertRaises(SystemExit) as e: go(repo=d)
                    self.assertIn(bad, str(e.exception)); go()

    def test_each_lab_names_the_files_it_opens(self):
        """what a lab passes as need against the season files its own code opens"""
        import ast; seen = {}
        for f in sorted(BT.rglob("*.py")):
            if f.name in ("season_final.py", "check.py") or f.name.startswith("check_"): continue
            for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
                if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "require_final":
                    self.assertGreaterEqual(len(n.args), 2, f"{f}: which files?"); a = n.args[1]; seen[f.relative_to(BT).as_posix()] = guard.BUILD if isinstance(a, ast.Name) and a.id == "BUILD" else ast.literal_eval(a)
        self.assertEqual(seen.pop("rookie_prices/class2024.py", ()), ())      # on scout-labs until the join
        self.assertEqual(seen, {"alpha_filter/january.py": ("nfl_week|stats",), "draft_list/lab.py": ("stats_player_week|nfl_week",), "draft_list_v2/jan_oneqb.py": ("stats_player_week|nfl_week",), "j33_rookie_order/lab.py": ("stats_player_week",), "j34_line_days/lab.py": (), "j39_neutral/lab.py": guard.BUILD,
                                "j7_lines_step/lab.py": ("stats",), "next_number/lab.py": ("stats", "ep"), "next_number/prep.py": ("stats", "ep"), "open_2024.py": ("nfl_week|stats",), "prospects_v3/january_exam.py": ("nfl_week",), "prospects_v3/january_exam_pos.py": ("nfl_week",), "range_fix2/lab.py": guard.BUILD, "ros_start/lab.py": ("stats", "ep"), "short_career/january.py": ("nfl_week|stats",), "third_source/lab.py": guard.BUILD, "trade_outlook/summer24.py": ("stats",), "usage_moves/jan2026.py": (), "y24_update/build.py": ("nfl_week", "roster_week", "injuries", "snaps")})      # check.py files are left out above; j64_gap/check.py reads none
        for f, need in {**seen, "draft_list_v2/jan_oneqb.py": ()}.items():      # jan_oneqb.py reads it through draft_list/lab.py
            code = (BT / f).read_text(encoding="utf-8").replace("{NFLV}/stats_player/stats_player_week_{y}.csv", "")      # an address, not a file in the folder
            for name in guard.FILES:
                opens = f'{name}_{{y}}.csv' in code; self.assertFalse(opens and name not in "|".join(need).split("|"), f"{f} opens {name}_ and doesn't name it")

    def test_the_exams_grade_by_the_rule_their_odds_were_locked_on(self):
        """(Dec 31, Fable) the two v3 exams were filed on the stat line; the rebuild counts a game by the snap, and they had followed it. What they open, and a man with a snap and no line"""
        V3 = str(BT / "prospects_v3"); sys.path.insert(0, V3); self.addCleanup(lambda: sys.path.remove(V3)); import january_exam as X, january_exam_pos as XP; opened = []
        class Raw:
            def csv(self, url, name, usecols=None):
                opened.append(name); y = int(name[-8:-4]); return pd.DataFrame([dict(player_id=i, season=y, week=w, season_type="REG", fantasy_points_ppr=p, receptions=2.0, passing_tds=1.0) for i, p, n in (("A", 16.0, 7), ("B", 16.0, 6), ("C", 10.0, 18)) for w in range(1, n + 1)])[usecols]
        q = X.filed_ppg(Raw(), 2024, 2026, "two"); self.assertEqual((q["A", 2026], q["B", 2026], q["C", 2026]), (16.0, 0.0, 10.0)); self.assertEqual(X.filed_ppg(Raw(), 2026, 2026, "one"), {("A", 2026): 0.0, ("B", 2026): 0.0, ("C", 2026): 10.0})
        self.assertEqual(XP.points("TE", Raw(), 2026)["A", 2026], 17.0); self.assertEqual(XP.points("RB", Raw(), 2026)["A", 2026], 16.0); self.assertEqual(XP.points("QB", Raw(), 2026)["C", 2026], 12.0)
        self.assertEqual({n.rsplit("_", 1)[0] for n in opened}, {"nfl_week"}); self.assertFalse([f for f in ("january_exam.py", "january_exam_pos.py") if "season_ppg(raw" in (BT / "prospects_v3" / f).read_text(encoding="utf-8") or "R.ppg(" in (BT / "prospects_v3" / f).read_text(encoding="utf-8")])

    def test_a_test_that_is_read_once_wont_start_another_way(self):
        """(Jan 1 2027, Fable) with the guard out of one of these, every check stayed green. The three graders outside open_2024.py, and the three that take a folder of their own on a made-up one. Each runs in the scratch copy, where the class is blank, and on a folder with nothing in it"""
        import open_2024 as O, subprocess; env = {k: v for k, v in os.environ.items() if k != "OPEN_2024"}
        with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as raw:
            root = O.copy(t); open(os.path.join(raw, "PRACTICE.txt"), "w").close(); go = lambda f, *a: subprocess.run([sys.executable, "-W", "ignore", os.path.basename(f), *a], cwd=os.path.join(root, os.path.dirname(f)), capture_output=True, text=True, env=env)
            for f, how, *_ in O.RUNS: r = go(f, how); self.assertNotEqual(r.returncode, 0, f); self.assertIn("run open_2024.py RAW", r.stderr, f); self.assertEqual(r.stdout, "", f)
            for f, a in (("draft_list/lab.py", ("--jan", raw)), ("draft_list_v2/jan_oneqb.py", (raw,)), ("rookie_prices/class2024.py", (raw, raw, raw, "--real"))): r = go(f, *a); self.assertNotEqual(r.returncode, 0, f); self.assertIn("holds made-up results", r.stderr, f)

    def test_a_grader_that_stops_shows_nothing_of_its_answer(self):
        """(Jan 1 2027, Fable) open_2024.py printed what a grader had said before it stopped, and the next start ran it again: whoever mended it had seen half the answer"""
        import contextlib, io, open_2024 as O; from unittest import mock
        with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as raw, tempfile.TemporaryDirectory() as out:
            for n, end in (("a", "open('a.txt', 'w').write('x')"), ("b", "open('b.txt', 'w').write('b says HALF'); sys.exit('no file here')")): os.makedirs(os.path.join(t, n)); open(os.path.join(t, n, "g.py"), "w").write(f"import sys; print('{n} says KEEP'); {end}")
            open(os.path.join(raw, "PRACTICE.txt"), "w").close(); said = io.StringIO(); runs = [(f"{n}/g.py", "--grade", f"{n}.txt", "", "") for n in "ab"]
            with mock.patch.multiple(O, RUNS=runs, HERE=t, copy=lambda _: t, fill=lambda *_: None, deal=lambda *_: None, seasons=lambda *_: None, require_final=lambda *_: None), mock.patch.object(sys, "argv", ["x", "--practice", raw, out]), contextlib.redirect_stdout(said):
                with self.assertRaises(SystemExit) as e: O.main()
            self.assertEqual(str(e.exception), "stopped: b/g.py"); self.assertIn("a says KEEP", said.getvalue()); self.assertNotIn("b says KEEP", said.getvalue()); self.assertIn("no file here", said.getvalue()); self.assertEqual(os.listdir(os.path.join(out)), ["a_g.py.txt"])      # and what it left behind isn't filed as its printout

    def test_an_answer_is_on_file_before_it_is_on_the_screen(self):
        """(Jan 1 2027, Fable) draft_list's verdict was on the screen and out/jan.json written when its last step, the real drafts, stopped it: no mark of the read, so the next start would have read again. Every one-time test outside open_2024.py goes through season_final.tell"""
        import ast, contextlib, io, types, season_final as SF
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "o", "x.txt"); said = io.StringIO()
            class Out(io.StringIO):
                def write(s, t): assert open(f, encoding="utf-8").read() == "one\ntwo\n"; return said.write(t)
            with contextlib.redirect_stdout(Out()): SF.tell(f, ["one", "two"])
            self.assertEqual(said.getvalue(), "one\ntwo\n")
        for f in ("draft_list/lab.py", "draft_list_v2/jan_oneqb.py", "rookie_prices/class2024.py", "short_career/january.py", "alpha_filter/january.py", "usage_moves/jan2026.py", "ros_start/lab.py", "trade_outlook/summer24.py",
                  "range_fix2/lab.py", "j67_jan/j67.py", "ros_tags/leftover_count.py", "prospects_v3/january_exam.py", "prospects_v3/january_exam_pos.py", "jan_age/j3_missed_season.py", "next_year_price/freeze.py", "j33_rookie_order/lab.py", "j34_line_days/lab.py", "j7_lines_step/lab.py", "third_source/lab.py", "middle_weekly/lab.py"):      # the second line: Fable's next check, the same night, found three of these still saying it as they went
            code = (BT / f).read_text(encoding="utf-8"); way = "once" if f.startswith(("j33", "j34", "j7_", "third", "middle")) else "tell"
            self.assertEqual(sum(isinstance(n, ast.Call) and getattr(n.func, "id", "") == way for n in ast.walk(ast.parse(code))), 1, f)
            for n in ast.walk(ast.parse(code)):      # and its say prints nothing in the real run: no print in it, or one behind a condition
                if isinstance(n, ast.Assign) and isinstance(n.value, ast.Lambda) and getattr(n.targets[0], "id", "") == "say":
                    free = [m for m in ast.walk(n.value) if isinstance(m, ast.Call) and getattr(m.func, "id", "") == "print"]; held = [m for b in ast.walk(n.value) if isinstance(b, ast.BoolOp) for m in b.values[1:]]; self.assertTrue(all(m in held for m in free), f)
        # all of a printout or none, and a lab that prints as it goes
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "x.txt"); said = io.StringIO()
            with self.assertRaises(UnicodeEncodeError), contextlib.redirect_stdout(said): SF.tell(f, ["VERDICT: SHIP", "\ud800"])
            self.assertEqual((said.getvalue(), os.path.exists(f)), ("", False))
            with self.assertRaises(SystemExit), contextlib.redirect_stdout(said):
                with SF.once(f, d): print("VERDICT: SHIP"); sys.exit("no file here")
            self.assertEqual((said.getvalue(), os.path.exists(f)), ("", False))
            with contextlib.redirect_stdout(said):
                with SF.once(f, d): print("one"); print("two")
            self.assertEqual((said.getvalue(), open(f, encoding="utf-8").read()), ("one\ntwo\n",) * 2)
            for go in (lambda: SF.once(f, d).__enter__(), lambda: (os.remove(f), open(os.path.join(d, "PRACTICE.txt"), "w").close(), SF.once(f, d).__enter__())):
                with self.assertRaises(SystemExit): go()
        # a v3 exam whose second position stops: nothing said, nothing on file; whole, both; a made-up folder is never filed
        V3 = str(BT / "prospects_v3"); sys.path.insert(0, V3); self.addCleanup(lambda: sys.path.remove(V3)); import january_exam_pos as XP; from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            n = []; raw = types.SimpleNamespace(d=d, csv=lambda *a, **k: pd.DataFrame(dict(season_type=["REG"], week=[18]))); f = os.path.join(d, "exam.txt")
            def score(pos, F, q, say=print, exam=True):
                say(f"{pos} VERDICT"); n.append(pos)
                if len(n) == 2: raise RuntimeError("the second position")
            with mock.patch.multiple(XP, Raw=lambda _: raw, READ=f, score=score, points=lambda *a: {}, put_right=lambda pos, K, q, say=print: say("put right")), mock.patch.object(SF, "require_final", lambda *a, **k: None), mock.patch.object(sys, "argv", ["x", "grade", d]):
                def go():
                    out = io.StringIO()
                    with contextlib.redirect_stdout(out): XP.main()
                    return out.getvalue()
                said = io.StringIO()
                with self.assertRaises(RuntimeError), contextlib.redirect_stdout(said): XP.main()
                self.assertEqual((said.getvalue(), os.path.exists(f)), ("", False)); self.assertEqual(go(), open(f, encoding="utf-8").read()); self.assertIn("VERDICT", open(f, encoding="utf-8").read())
                with self.assertRaises(SystemExit): go()
                os.remove(f); open(os.path.join(d, "PRACTICE.txt"), "w").close(); self.assertTrue(go().startswith("PRACTICE")); self.assertFalse(os.path.exists(f))
        # the draft list's own run, its last step broken: nothing said, nothing written
        sys.path.insert(0, str(BT / "draft_list")); self.addCleanup(lambda: sys.path.remove(str(BT / "draft_list"))); import importlib.util as U; s = U.spec_from_file_location("dl_lab", BT / "draft_list" / "lab.py"); L = U.module_from_spec(s); sys.modules["dl_lab"] = L; self.addCleanup(lambda: sys.modules.pop("dl_lab")); s.loader.exec_module(L); import jan, season_final
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "out")); keep = (jan.run, season_final.require_final, sys.argv); self.addCleanup(lambda: (setattr(jan, "run", keep[0]), setattr(season_final, "require_final", keep[1]), setattr(sys, "argv", keep[2]))); L.HERE = d; season_final.require_final = lambda *a, **k: None; sys.argv = ["lab.py", "--jan", d]
            def broken(lab, raw, drafts, say): say("VERDICT: SHIP"); raise RuntimeError("the real drafts")
            jan.run = broken; out = io.StringIO()
            with contextlib.redirect_stdout(out), self.assertRaises(RuntimeError): L.main()
            self.assertNotIn("VERDICT", out.getvalue()); self.assertEqual(os.listdir(os.path.join(d, "out")), [])
            jan.run = lambda lab, raw, drafts, say: (say("VERDICT: SHIP"), dict(cls=2024, pairs={}))[1]
            with contextlib.redirect_stdout(out): L.main()
            self.assertIn("VERDICT", out.getvalue()); self.assertEqual(sorted(os.listdir(os.path.join(d, "out"))), ["jan.json", "jan.txt"])

    def test_the_prices_test_looks_for_the_made_up_mark_in_both_folders(self):
        import season_final as SF
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            SF.read_once(os.path.join(a, "no.txt"), a, b); open(os.path.join(b, "PRACTICE.txt"), "w").close()
            for q in ((a, b), (b, a)):
                with self.assertRaises(SystemExit) as e: SF.read_once(os.path.join(a, "no.txt"), *q)
                self.assertIn("holds made-up results", str(e.exception))
        self.assertIn("read_once(OUT, a[2], folder)", (BT / "rookie_prices" / "class2024.py").read_text(encoding="utf-8"))

    def test_the_middle_exam_takes_only_rows_that_say_they_are_real(self):
        """(Jan 1 2027, Fable) J134's exam: marked rows, and rows with no word, stop it before it opens anything; real ones get past that, to data this empty home doesn't have"""
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            N = pd.DataFrame(dict(season=[2026], week=[16], ppr=[1.0]))
            for nm, mark, why in (("marked", [True], "made-up results"), ("none", None, "no word on whether"), ("real", [False], "")):
                f = os.path.join(t, nm + ".pkl"); (N if mark is None else N.assign(made_up=mark)).to_pickle(f)
                r = subprocess.run([sys.executable, "-W", "ignore", str(BT / "middle_weekly" / "lab.py"), "--jan", f], capture_output=True, text=True, env={**os.environ, "HOME": t}); self.assertNotEqual(r.returncode, 0, nm); self.assertIn(why, r.stderr, nm); self.assertEqual(r.stdout, "", nm); self.assertEqual("Traceback" in r.stderr, nm == "real", nm)
        self.assertFalse((BT / "middle_weekly" / "out" / "jan.txt").exists())

    def test_the_three_graders_start_in_the_copy_open_2024_makes(self):
        """(Dec 31, Fable) the copy lacked a file the live builders read since Dec 30, and all three stopped on their first line. Loads each in the copy; runs none"""
        import open_2024 as O, subprocess
        with tempfile.TemporaryDirectory() as t:
            root = O.copy(t)
            for f, *_ in O.RUNS:
                r = subprocess.run([sys.executable, "-W", "ignore", "-c", f"import runpy, sys; sys.path.insert(0, '.'); runpy.run_path({os.path.basename(f)!r}, run_name='loaded')"], cwd=os.path.join(root, os.path.dirname(f)), capture_output=True, text=True); self.assertEqual(r.returncode, 0, f"{f}: {r.stderr[-400:]}")
            os.remove(os.path.join(t, "scripts", "model_facts.py")); r = subprocess.run([sys.executable, "-W", "ignore", "-c", "import runpy; runpy.run_path('january24.py', run_name='loaded')"], cwd=os.path.join(root, "rookies_v2"), capture_output=True, text=True); self.assertNotEqual(r.returncode, 0)

    def test_each_grader_is_read_once_and_a_stop_loses_nothing(self):
        """(Dec 31, Fable) one of the three stopping left the other two read and the start shut; run by hand after the refit each would have written a second answer over its first. Three small graders in place of the real ones"""
        import contextlib, io, open_2024 as O, season_final as SF
        body = "import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from season_final import opened, read_once; opened(); read_once('out.txt')\nif os.path.exists('BREAK'): sys.exit('broken')\nopen('out.txt', 'w').write(os.path.basename(os.getcwd())); print('graded')\n"
        with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as raw:
            here = os.path.join(t, "scripts", "backtests"); [os.makedirs(os.path.join(here, d)) for d in "abc"]; [open(os.path.join(here, d, "g.py"), "w").write(body) for d in "abc"]; open(os.path.join(here, "b", "BREAK"), "w").close(); import shutil; shutil.copy(SF.__file__, here)
            keep = {n: getattr(O, n) for n in ("HERE", "RUNS", "require_final", "seasons", "compare", "fill", "copy")}; self.addCleanup(lambda: [setattr(O, n, v) for n, v in keep.items()]); old = sys.argv; self.addCleanup(lambda: setattr(sys, "argv", old)); say = io.StringIO()
            O.HERE, O.RUNS = here, [(f"{d}/g.py", "--grade", "out.txt", "lock", d) for d in "abc"]; O.require_final = O.compare = O.fill = lambda *a: None; O.seasons = lambda raw: {}; O.copy = lambda s: shutil.copytree(here, os.path.join(s, "x")); sys.argv = ["open_2024.py", raw]
            have = lambda: [d for d in "abc" if os.path.exists(os.path.join(here, d, "out.txt"))]
            with contextlib.redirect_stdout(say):
                with self.assertRaises(SystemExit) as e: O.main()
                self.assertEqual((str(e.exception), have()), ("stopped: b/g.py", ["a", "c"])); open(os.path.join(here, "a", "out.txt"), "w").write("first read"); os.remove(os.path.join(here, "b", "BREAK")); O.main(); self.assertEqual(have(), ["a", "b", "c"]); self.assertEqual(open(os.path.join(here, "a", "out.txt")).read(), "first read")
                with self.assertRaises(SystemExit) as e: O.main()
            self.assertIn("read already", str(e.exception)); self.assertIn("not run again: a/g.py, c/g.py", say.getvalue())
            r = lambda env: __import__("subprocess").run([sys.executable, "g.py"], cwd=os.path.join(here, "a"), capture_output=True, text=True, env={**os.environ, **env}); self.assertIn("run open_2024.py RAW", r({"OPEN_2024": ""}).stderr); self.assertIn("read already", r({"OPEN_2024": "1"}).stderr)
            with self.assertRaises(SystemExit): open(os.path.join(raw, "PRACTICE.txt"), "w").close(); SF.read_once(os.path.join(raw, "no.txt"), raw)

    def test_every_one_time_test_asks_before_it_writes(self):
        """the three behind open_2024.py and the two draft-list reads call read_once with the printout refit.py looks for"""
        sys.path.insert(0, str(BT / ".." / "predraft")); import seasons as D
        for f, o in (("p2_average/january24.py", "january24.txt"), ("year2_price/fresh.py", "fresh24.txt"), ("rookies_v2/january24.py", "january24.txt"), ("draft_list/lab.py", "jan.txt"), ("draft_list_v2/jan_oneqb.py", "jan_oneqb.txt")):
            s = (BT / f).read_text(encoding="utf-8"); self.assertRegex(s, r"read_once\(os\.path\.join\(HERE, [^)]*\"" + o.replace(".", r"\.")); self.assertTrue([x for x in D.READ[2024] if x.startswith(f.split("/")[0] + "/") and x.endswith("/" + o)], f)

    def test_made_rows_have_to_reach_week_18(self):
        Z = pd.DataFrame([dict(season=s, week=w) for s in (2025, 2026) for w in range(1, 19) for _ in range(10)]); g = pd.DataFrame([dict(game_type="REG", season=2026, week=w, home_team="A", away_team="B", home_score=3.0) for w in range(1, 19)]); t = lambda z: guard.thin(z, "x", g); self.assertEqual(t(Z), "")
        self.assertIn("Week 16, 17, 18:", t(Z[(Z.season < 2026) | (Z.week < 16)])); self.assertIn("Week 7:", t(Z.drop(Z[(Z.season == 2026) & (Z.week == 7)].index[:7]))); self.assertIn("Week 1, 2, 3", t(Z[Z.season < 2026])); self.assertIn("Week 16, 17, 18:", guard.thin(Z[Z.week < 16], "x", g[g.week <= 18]))

    def test_every_lab_stops_before_the_season_is_final(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "games.csv"); self.games(np.nan).to_csv(p, index=False)
            real = L39.build, L33.run; self.addCleanup(lambda: (setattr(L39, "build", real[0]), setattr(L33, "run", real[1])))   # with a broken guard this fails here, and never reaches the real builder
            L39.build = L33.run = lambda *a, **k: self.fail("the guard let a lab through")
            for f in (lambda: L39.score(d, d), lambda: L34.score("none.pkl", "none.csv", p), lambda: L33.build(d, "none.json", "none.csv", d)):
                with self.assertRaises(SystemExit) as e: f()
                self.assertIn("isn't final", str(e.exception))


class Neutral(unittest.TestCase):
    S = {"ids": {"PAR00": [48.9, 2.3, "open"], "MAD01": [40.4, -3.7, "retractable"], "DET00": [42.3, -83.0, "dome"], "LAX01": [33.9, -118.3, "dome"]}, "by_name": {}}

    def test_flags_and_roofs(self):
        g = pd.DataFrame([[2026, 7, "NO", "Neutral", "PAR00", "Stade de France", "dome"], [2026, 9, "ATL", "Neutral", "MAD01", "Bernabeu", "closed"], [2022, 11, "BUF", "Neutral", "DET00", "Ford Field", "dome"],
                          [2025, 1, "LAC", "Neutral", "LAX01", "SoFi Stadium", "dome"], [2025, 11, "MIA", "Neutral", "MIA00", "Hard Rock Stadium", "outdoors"], [2016, 7, "LA", "Neutral", "LON01", "Twickenham Stadium", "outdoors"],
                          [2026, 2, "LAC", "Home", "LAX01", "SoFi Stadium", "dome"]], columns=["season", "week", "home_team", "location", "stadium_id", "stadium", "roof"])
        ch, un = neutral.fix(g, self.S)
        self.assertEqual(list(g.neutral), [1, 1, 1, 1, 1, 1, 0]); self.assertEqual(list(g.roof), ["outdoors", "closed", "dome", "outdoors", "closed", "outdoors", "dome"])
        self.assertEqual({(c[0], c[2]) for c in ch}, {(2026, "NO"), (2025, "LAC"), (2025, "MIA")}); self.assertEqual([u[2] for u in un], ["LA"])   # a stadium we don't know keeps its roof and is named

    def test_the_real_list_knows_every_2025_game_and_stadium(self):
        self.assertEqual(len(neutral.REAL_2025), 7); self.assertEqual({r for _, r in neutral.REAL_2025.values()}, {"outdoors", "closed"})

    def test_patches_fit_the_builder(self):
        for v in L39.VARIANTS: compile(L39.patched(v), v, "exec")
        self.assertIn('"is_home": 1.0 - sc.neutral', L39.patched("both")); self.assertNotIn("sc.neutral", L39.patched("codes"))

    def rows(self, shift, weeks=60):
        r = np.random.default_rng(0); n = weeks * 40; a = pd.DataFrame(dict(player_id=np.arange(n), season=2014 + np.arange(n) // (20 * 40), week=np.arange(n) // 40, position="WR", ppr=r.gamma(2, 5, n)))
        a["proj"] = 10.0; b = a.copy(); b["proj"] = 10.0 + shift * (1 if shift < 0 else np.sign(a.ppr - 10)) if shift else a.proj; return a, b

    def test_verdict(self):
        a, b = self.rows(1.0); self.assertEqual(L39.compare(a, b)["verdict"], "go"); self.assertLess(L39.compare(a, b)["hi"], 0)     # better
        self.assertEqual(L39.compare(b, a)["verdict"], "stop")                                                                         # the same change the other way round: worse, clear of 0
        c = L39.compare(a, a.iloc[:-5]); self.assertEqual((c["moved"], c["mean"], c["lost"], c["verdict"]), (0, 0.0, 5, "go"))
        n = a.copy(); n["proj"] += np.random.default_rng(3).normal(0, .02, len(n)); self.assertEqual(L39.compare(a, n)["verdict"], "go")   # noise, worse in some seasons, doesn't stop a fix


class LineDays(unittest.TestCase):
    TUE = datetime(2026, 12, 15, 20, 13, tzinfo=timezone.utc)

    def sched(self, sp=3.0):
        return pd.DataFrame([["g1", "REG", 2026, 15, "2026-12-17", "20:15", "KC", "LV", sp, 45.0], ["g2", "REG", 2026, 15, "2026-12-20", "13:00", "BUF", "MIA", sp, 50.0], ["g3", "REG", 2026, 15, "2026-12-21", "20:15", "SF", "LA", sp, 48.0], ["g4", "REG", 2026, 15, "2026-12-20", "16:25", "GB", "DET", sp, 44.0]],
                            columns=["game_id", "game_type", "season", "week", "gameday", "gametime", "home_team", "away_team", "spread_line", "total_line"])

    def run_asof(self, commits):
        times = [int(t.timestamp()) for t, _ in commits]; return asof.as_of(self.sched(), times, lambda i: self.sched(commits[i][1]), [2026])

    def test_a_line_posted_after_the_build_is_not_used(self):
        A = self.run_asof([(self.TUE - timedelta(hours=5), 1.0), (self.TUE + timedelta(minutes=1), 9.0)]); v = A[A.game_id == "g2"].set_index("day").spread_line
        self.assertEqual((v["tue"], v["wed"]), (1.0, 9.0))
        A = self.run_asof([(self.TUE, 7.0)]); self.assertEqual(A[(A.game_id == "g2") & (A.day == "tue")].spread_line.iloc[0], 7.0)   # at the very moment: in

    def test_a_game_that_has_started_keeps_the_line_of_its_last_build(self):
        days = [self.TUE + timedelta(days=i, hours=-9) for i in (1, 2, 4, 5)]; A = self.run_asof([(self.TUE - timedelta(hours=1), 1.0)] + [(d, float(i + 2)) for i, d in enumerate(days)])
        th = A[A.game_id == "g1"].set_index("day"); self.assertEqual(list(th.used), ["tue", "wed", "thu", "thu", "thu"]); self.assertEqual(th.spread_line["sun"], th.spread_line["thu"])
        self.assertEqual(list(A[A.game_id == "g3"].used), ["tue", "wed", "thu", "sat", "sun"])

    def test_before_the_first_commit_there_is_no_line(self):
        A = self.run_asof([(self.TUE + timedelta(days=1), 2.0)]); self.assertTrue(A[A.day == "tue"].spread_line.isna().all()); self.assertTrue(A[A.day == "sat"].spread_line.notna().all())

    def test_sunday_with_no_new_commit_equals_the_file(self):
        A = self.run_asof([(self.TUE - timedelta(days=1), 3.0)]); s = A[A.day == "sun"].merge(self.sched(), on="game_id", suffixes=("", "_f")); self.assertTrue((s.spread_line == s.spread_line_f).all())

    def games(self, seasons=(2024, 2025), weeks=6):
        r = np.random.default_rng(5); T = ["A", "B", "C", "D"]; pr = [(0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2)]; o = []
        for s in seasons:
            for w in range(1, weeks + 1):
                a, b, c, d = pr[w % 3]
                for h, v in ((a, b), (c, d)): o.append(("REG", s, w, T[h], T[v], float(r.integers(-7, 8)), float(r.integers(38, 54))))
        return pd.DataFrame(o, columns=["game_type", "season", "week", "home_team", "away_team", "spread_line", "total_line"])

    def test_no_lines_never_sees_the_week_being_scored_or_a_later_one(self):
        g = self.games(); a = L34.no_lines(g).set_index(["season", "week", "team"]).sort_index(); h = g.copy(); m = (h.season == 2025) & (h.week >= 4); h.loc[m, "total_line"] += 30; b = L34.no_lines(h).set_index(["season", "week", "team"]).sort_index()
        early = [i for i in a.index if i[0] == 2024 or i[1] <= 4]; self.assertTrue(np.allclose(a.loc[early, L34.LINE], b.loc[early, L34.LINE])); self.assertFalse(np.allclose(a.loc[(2025, 5)], b.loc[(2025, 5)]))
        t = L34.by_team(g).set_index(["season", "week", "team"]).implied_team_total; want = (t[2025, 1, "A"] + t[2025, 2, "A"] + 4 * t[2024, :, "A"].mean()) / 6; self.assertAlmostEqual(a.loc[(2025, 3, "A"), "implied_team_total"], want)
        self.assertTrue(np.allclose(a.implied_team_total + a.opp_implied, a.total_line))

    def test_by_team_is_the_builders_arithmetic(self):
        t = L34.by_team(pd.DataFrame(dict(season=[2025], week=[3], home_team=["A"], away_team=["B"], spread_line=[3.0], total_line=[47.0]))).set_index("team"); self.assertEqual((t.implied_team_total["A"], t.implied_team_total["B"], t.opp_implied["A"], t.team_spread["B"]), (25.0, 22.0, 22.0, -3.0))

    def scored(self, tue):
        r = np.random.default_rng(1); n = 6000; y = r.normal(10, 6, n); sig = r.normal(0, 2, n); d = pd.DataFrame(dict(season=2021 + np.arange(n) % 5, week=2 + np.arange(n) % 17, position=np.where(np.arange(n) % 2, "WR", "RB"), ppr=y + sig, full=True))
        d["none"] = 10.0; d["close"] = 10 + sig
        for k in L34.DAYS: d[k] = 10 + tue * sig
        return d

    def test_share_left(self):
        for part, want in ((1.0, 1.0), (0.0, 0.0), (0.5, 0.75)):   # half the signal keeps three quarters of the gain in squared error
            s, lo, hi, gain = L34.left(self.scored(part), "tue"); self.assertAlmostEqual(s, want, delta=0.06); self.assertGreater(gain, 0); self.assertLessEqual(lo, s + 1e-9); self.assertGreaterEqual(hi, s - 1e-9)

    def test_projecting_everybody_lower_is_not_skill(self):
        d = self.scored(1.0); d["tue"] = d.close - 1.5; m = L34.matched(d, ["close", "tue", "none"]); self.assertTrue(np.allclose(m.tue, m.close))

    def test_pairs(self):
        d = pd.DataFrame(dict(season=2024, week=3, position="WR", ppr=np.arange(40.0), good=np.arange(40.0), bad=-np.arange(40.0), flat=5.0)); d["avg"] = 0; s, n = L34.pairs(d, ["good", "bad", "flat"]); self.assertEqual((s["good"], s["bad"], s["flat"]), (1.0, 0.0, 0.5)); self.assertEqual(n, 25 * 24 // 2)

    def test_swap_leaves_a_missing_line_empty(self):
        x = pd.DataFrame(dict(season=[2025, 2025], week=[1, 1], team=["A", "Z"], other=[1, 2], **{c: [0.0, 0.0] for c in L34.LINE}), index=[7, 9]); y = L34.swap(x, L34.by_team(self.games())); self.assertEqual(list(y.index), [7, 9]); self.assertTrue(y.loc[7, L34.LINE].notna().all() and y.loc[9, L34.LINE].isna().all()); self.assertEqual(list(y.other), [1, 2])


class RookieOrder(unittest.TestCase):
    IDS = {**{str(i): (f"g{i}", 2023, "WR") for i in range(1, 16)}, "90": ("g90", 2018, "RB"), "91": ("g91", 2019, "RB"), "92": ("g92", 2017, "RB"), "93": ("g93", 2016, "RB"), "50": ("g50", 2023, "K"), "77": (None, 2023, "TE")}

    def draft(self, order, **k):
        return dict(dict(lg=0, season=2023, teams=12, sf=True, tep=1.0, day=3.0, picks=[[i + 1, p, "WR", False] for i, p in enumerate(order)]), **k)

    def test_what_counts_as_a_rookie_draft(self):
        P = [str(i) for i in range(1, 14)]; ok = lambda d: L33.rookies(d, self.IDS) is not None
        self.assertTrue(ok(self.draft(P))); self.assertFalse(ok(self.draft(P, day=-2.0)))   # held before the NFL draft
        self.assertFalse(ok(self.draft(P, day=None))); self.assertFalse(ok(self.draft(P, teams=24))); self.assertFalse(ok(self.draft(P[:11]))); self.assertFalse(ok(self.draft(P, season=2022)))
        self.assertFalse(ok(self.draft(P[:9] + ["90", "91", "92", "93"])))   # a third veterans
        d = self.draft(P); d["picks"][0][3] = True; self.assertEqual(L33.rookies(d, self.IDS), P[1:])        # a keeper is left out, a rookie one too
        self.assertEqual(L33.rookies(self.draft(["50"] + P), self.IDS), P)                                   # a kicker takes no slot

    def test_being_left_out_of_a_draft_counts_against_a_player(self):
        a = [str(i) for i in range(1, 14)]; b = a[:3] + ["14"] + a[3:12]   # 14 goes fourth in 6 of 10 drafts and isn't taken in the rest; 15 goes first in 4 of 10
        D = [self.draft(b)] * 6 + [self.draft(["15"] + a[:12])] * 4; s, n, under = L33.slots(D, self.IDS, 2023, True); self.assertEqual(n, 10); self.assertNotIn("15", s); self.assertEqual(under, 1)
        self.assertGreaterEqual(s["14"][0], 4); self.assertLess(s["3"][0], s["14"][0])

    def test_the_middle_slot_counts_the_drafts_that_passed_on_him(self):
        a = [str(i) for i in range(1, 14)]; early, late = a[:1] + ["14"] + a[1:12], a[:9] + ["14"] + a[9:12]   # second in 3 drafts, tenth in 3, not taken in 4: the middle of all ten is tenth, not sixth
        s, n, _ = L33.slots([self.draft(early)] * 3 + [self.draft(late)] * 3 + [self.draft(a)] * 4, self.IDS, 2023, True); self.assertEqual((n, s["14"][0]), (10, 10)); self.assertEqual(s["14"][1], 6)

    def test_too_few_drafts_keep_the_stand_in(self):
        P = [str(i) for i in range(1, 14)]; D = [self.draft(P)] * 19; R, _ = L33.real_orders(D, self.IDS, [2023]); self.assertEqual(R["sf"], {}); R, _ = L33.real_orders(D + [self.draft(P)], self.IDS, [2023]); self.assertEqual(R["sf"][2023][:2], ["g1", "g2"]); self.assertEqual(R["1qb"], {})
        R, _ = L33.real_orders(D + [self.draft(P)], self.IDS, [2023], tep=False); self.assertEqual(R["sf"], {})

    def test_the_patched_order(self):
        ns = dict(pd=pd, RB_UP=18, _REAL={"sf": {"2023": ["c", "a"]}}); exec("def order(df, qb_shift, fmt):" + L33.SRC.split("def order(df, qb_shift):")[1].split("\n\n\n")[0].replace(L33.A_ORDER.rstrip("\n"), L33.REAL.rstrip("\n")), ns)
        d = pd.DataFrame(dict(season=[2022] * 3 + [2023] * 4, pick=[5, 30, 9, 1, 2, 3, 15], position=["WR", "RB", "QB", "WR", "WR", "WR", "RB"], gid=["x", "y", "z", "a", "b", "c", "d"]))
        o = ns["order"](d, 0, "sf"); get = lambda y: list(o[o.season == y].sort_values("rk").gid)
        self.assertEqual(get(2022), ["x", "z", "y"]); self.assertEqual(get(2023), ["c", "a", "d", "b"])      # real order first (c, a), then the rest in stand-in order (the RB moved up 18)
        self.assertEqual(sorted(o[o.season == 2023].rk), [1, 2, 3, 4]); self.assertEqual(list(ns["order"](d, 0, "1qb").query("season == 2023").sort_values("rk").gid), ["d", "a", "b", "c"])

    def test_nothing_saved_can_name_a_league_or_a_person(self):
        lg = dict(league_id="123456789012345678", name="Secret League", settings=dict(num_teams=12), roster_positions=["QB", "SUPER_FLEX"], scoring_settings=dict(bonus_rec_te=0.5)); dr = dict(draft_id="876543210987654321", season="2024", settings=dict(rounds=4), start_time=1714867200000, status="complete", creators=["111111111111111111"])
        r = F33.row(3, lg, dr, [dict(pick_no=1, player_id="11560", picked_by="222222222222222222", roster_id=4, metadata=dict(position="QB", first_name="X"), is_keeper=None)]); t = json.dumps(r); self.assertNotRegex(t, r"\d{17,}"); self.assertNotIn("Secret", t); self.assertEqual(set(r), {"lg", "season", "teams", "sf", "tep", "day", "picks"}); self.assertEqual(r["picks"], [[1, "11560", "QB", False]]); self.assertAlmostEqual(r["day"], 7.0, delta=0.1)
        self.assertTrue(F33.wanted(dr)); self.assertFalse(F33.wanted(dict(dr, type="auction"))); self.assertFalse(F33.wanted(dict(dr, settings=dict(rounds=25)))); self.assertFalse(F33.wanted(dict(dr, season="2019")))


class EndToEnd(unittest.TestCase):
    """Each lab from its command to its verdict on made-up files, so January isn't the first time a line of it runs."""

    def out(self, f):
        import contextlib, io
        b = io.StringIO()
        with contextlib.redirect_stdout(b): f()
        return b.getvalue()

    def final(self, d):
        open(os.path.join(d, "PRACTICE.txt"), "w").close()      # a short made-up schedule
        g = LineDays().games((2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026), 8); g["game_id"] = [f"x{i}" for i in range(len(g))]; g["home_score"], g["location"] = 20.0, "Home"; p = os.path.join(d, "games.csv"); g.to_csv(p, index=False); z = pd.DataFrame(sorted(guard.played(g.assign(game_type="REG"))), columns=["team", "week"])
        for f in guard.BUILD: z.rename(columns={"team": guard.FILES.get(f, "team")}).to_csv(os.path.join(d, f"{f}_2026.csv"), index=False)      # the season's files, whole
        self.whole = z; return g, p

    def test_j39(self):
        with tempfile.TemporaryDirectory() as d:
            _, p = self.final(d); a, b = Neutral().rows(1.0); o = os.path.join(d, "o"); os.makedirs(o)
            for v, x in (("base", a), ("neutral", b), ("codes", a), ("both", b)): x.assign(is_home=0.0 if v in ("neutral", "both") else 1.0).to_pickle(os.path.join(o, v + ".pkl"))
            t = self.out(lambda: L39.score(d, o)); self.assertIn("stamp:", t); self.assertEqual(t.count("goes in"), 3); self.assertIn("neutral against today's builder", t)

    def test_j34(self):
        with tempfile.TemporaryDirectory() as d:
            g, p = self.final(d); r = np.random.default_rng(2); bt = L34.by_team(g); F = ["f1", "is_home"] + L34.LINE; rows = []
            for t in bt.itertuples():
                for pos in L34.POS:
                    for k in range(5): rows.append((f"{t.team}{pos}{k}", t.season, t.week, pos, t.team, t.implied_team_total, t.team_spread, t.total_line, t.opp_implied))
            T = pd.DataFrame(rows, columns=["player_id", "season", "week", "position", "team", "implied_team_total", "team_spread", "total_line", "opp_implied"]); T["f1"], T["is_home"], T["tier_t"] = r.normal(0, 1, len(T)), 0.0, 1.0
            T["c_rec"] = (T.implied_team_total * .3 + T.f1 + r.normal(0, 1, len(T))).clip(lower=0); T["ppr"] = T.c_rec + 1
            for q in ("QB", "RB", "WR"): T["is" + q] = (T.position == q).astype(float)
            fr = os.path.join(d, "frame.pkl"); pd.to_pickle(dict(train=T, F=F, F_COMP=[], F_TIER=["tier_t"]), fr); A = pd.concat([g[["season", "week", "game_id", "home_team", "away_team", "spread_line", "total_line"]].assign(day=x) for x in L34.DAYS]); m = A.day == "tue"; A.loc[m, "total_line"] += r.normal(0, 12, m.sum()); A.loc[(A.day == "wed") & (A.week == 5) & (A.season == 2022), "total_line"] = np.nan
            ln = os.path.join(d, "lines.csv"); A.to_csv(ln, index=False); real = L34.step0; L34.step0 = lambda f: None   # step 0 needs the 2024 rows of the real recipe's copy: it has its own run
            try: t = self.out(lambda: L34.score(fr, ln, p))
            finally: L34.step0 = real
            self.assertIn("closing lines equal the training rows' on", t); self.assertIn("2022: fit on 2019-2021", t); self.assertIn("sun: 100% of the lines' gain left", t); self.assertIn("may run when it has a slot", t); self.assertRegex(t, r"2022: .* 80 left out"); self.assertIn("2020, apart", t)

    def test_j33(self):
        with tempfile.TemporaryDirectory() as d:
            _, p = self.final(d); r = np.random.default_rng(4); picks, ids, wk = [], [], []
            for y in range(2015, 2024):
                for n in range(1, 61): picks.append((y, n * 4, ["WR", "RB", "QB", "TE"][n % 4], f"g{y}-{n}", f"P {y} {n}")); ids.append((y * 100 + n, f"g{y}-{n}", y, ["WR", "RB", "QB", "TE"][n % 4]))
            pd.DataFrame(picks, columns=["season", "pick", "position", "gsis_id", "pfr_player_name"]).to_csv(os.path.join(d, "draft_picks.csv"), index=False); pd.DataFrame(ids, columns=["sleeper_id", "gsis_id", "draft_year", "position"]).to_csv(os.path.join(d, "ids.csv"), index=False)
            for y in range(2015, 2027): pd.DataFrame([(q[3], y, w, "REG", max(0, 22 - q[1] / 14 + r.normal(0, 3)), 3, 1) for q in picks if q[0] <= y for w in range(1, 10)], columns=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions", "passing_tds"]).pipe(lambda w: pd.concat([w, self.whole.assign(player_id="none", season=y, season_type="REG")])).to_csv(os.path.join(d, f"stats_player_week_{y}.csv"), index=False)
            dr = [dict(lg=i, season=2023, teams=12, sf=True, tep=1.0, day=4.0, picks=[[k + 1, str(202300 + n), "", False] for k, n in enumerate(sorted(range(1, 61), key=lambda n: -n + r.normal(0, 2))[:48])]) for i in range(25)]
            f = os.path.join(d, "drafts.json"); json.dump(dict(drafts=dr), open(f, "w")); real = L33.step0; L33.step0 = lambda raw: None   # step 0 compares with the live file: it has its own run
            whole = lambda: L33.built(d, f, os.path.join(d, "ids.csv"), os.path.join(d, "o"), os.path.join(d, "build.txt")); table = os.path.join(d, "o", "pick-odds.json"); counts = L33.real_orders; import season_final as SF; made = SF.made
            try:
                with self.assertRaises(SystemExit) as e: self.out(whole)
                self.assertIn("made-up results", str(e.exception)); SF.made = lambda raw: False      # from here as on real ones
                n = []; L33.real_orders = lambda *a, **k: (n.append(1), sys.exit("stopped near its end") if k else counts(*a, **k))[1]      # the last thing it reads is the leagues without a TE premium
                with self.assertRaises(SystemExit): self.out(whole)
                self.assertFalse(os.path.exists(table)); self.assertFalse(os.path.exists(os.path.join(d, "build.txt"))); L33.real_orders = counts; t = self.out(whole)      # a stop leaves no table under its own name, and no mark: it can be run again
                with self.assertRaises(SystemExit): self.out(whole)
            finally: L33.step0 = real; L33.real_orders = counts; SF.made = made
            self.assertIn("sf: classes with a real order [2023]", t); self.assertIn("all in real-order classes: True", t); self.assertRegex(t, r"players who change group: [1-9]"); self.assertIn("1qb: classes with a real order []", t); self.assertIn("  *", t); self.assertIn("Nothing live was changed", t)
            new = json.load(open(table)); self.assertEqual(len(new["sf"]), 8); self.assertEqual(open(os.path.join(d, "build.txt"), encoding="utf-8").read(), t)


if __name__ == "__main__":
    unittest.main()
