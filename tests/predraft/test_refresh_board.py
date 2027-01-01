"""prospects_v3/refresh_board.py: Prospects 2.0 on a moved board and after the draft, with nothing fit again (Dec 31 2026).

    python3 tests/predraft/test_refresh_board.py [Refresh.test]          # numpy, pandas, scikit-learn, node; no downloads, no result of a 2024-2026 player is read

Works on copies in a scratch folder: the live files with picks moved by hand, and the made-up draft of tests/site/fixtures/postdraft. wr-model.yml runs it every morning after the refresh, so it has to hold on a board, during the draft
and on a class just drafted. The room of .002 of a point is export_fit.NEAR's: the weights are fit on one machine and the rebuild here on another.
"""
import json, os, shutil, subprocess, sys, tempfile, unittest, warnings
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); warnings.filterwarnings("ignore")
ARGS, sys.argv = sys.argv, sys.argv[:1]; sys.path.insert(0, os.path.join(ROOT, "scripts", "backtests", "prospects_v3")); import refresh_board as R; sys.argv = ARGS
LB, POS, POST = R.E.L, R.POS, os.path.join(ROOT, "tests", "site", "fixtures", "postdraft"); FILES = [*(f"data/predraft-{p.lower()}.json" for p in POS), R.FIT, R.PAGE, R.CASES, "data/board-consensus.json", "draft_latest.json"]
load = lambda d, f: json.load(open(os.path.join(d, f)))
def save(d, f, x): json.dump(x, open(os.path.join(d, f), "w"))
rows = lambda d, C: [dict(zip(d["fields"], r)) for r in d["rows"] if r[1] == C]


class Refresh(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="board-"); self.C = load(ROOT, R.PAGE)["season"]; d = load(ROOT, "data/predraft-wr.json")["current"]
        if d["phase"] == "final" and not (R.drafted(ROOT) == (d["season"], True)): self.skipTest("the draft is under way: the page's rows wait for all of it (test_the_draft)") if self._testMethodName != "test_the_draft" else None
        for f in FILES: os.makedirs(os.path.dirname(os.path.join(self.d, f)), exist_ok=True); shutil.copy(os.path.join(ROOT, f), os.path.join(self.d, f))
    def tearDown(self): shutil.rmtree(self.d)
    def change(self, p, fn):
        """fn(row as a dict, its place) on every row of the class on the boards; None drops him"""
        f = f"data/predraft-{p.lower()}.json"; x = load(self.d, f); k = x["fields"]; new, i = [], 0
        for r in x["rows"]:
            if r[k.index("yr")] != self.C: new.append(r); continue
            q = fn(dict(zip(k, r)), i); i += 1; new += [[q[a] for a in k]] if q else []
        x["rows"] = new; save(self.d, f, x)
    def move(self):
        """seven picks later for the first four, two men at one pick, a new name, one gone, and the places among the receivers with it. On a drafted class the same with its real picks"""
        at = "bd" if load(self.d, "data/predraft-wr.json")["current"]["phase"] == "projected" else "pk"
        def fn(q, i):
            if q[at] is None: return q
            if i < 4: q[at] += 7
            return None if i == 5 else dict(q, n="Newly Listed") if i == 7 else q
        for p in POS:
            self.change(p, fn); f = f"data/predraft-{p.lower()}.json"; x = load(self.d, f); k = x["fields"]; L = [r for r in x["rows"] if r[k.index("yr")] == self.C and r[k.index(at)] is not None]; L[1][k.index(at)] = L[0][k.index(at)]
            for i, r in enumerate(sorted(L, key=lambda r: r[k.index(at)])): r[k.index("rk")] = i + 1
            save(self.d, f, x)
    def go(self, write=True):
        files, why = R.build(self.d)
        if files and write: R.write(self.d, files)
        return files, why
    def node(self):
        """the page's own sums on the three files"""
        for f in ("beta-odds.js", "tests/site/check_beta_odds.mjs"): shutil.copy(os.path.join(ROOT, f), os.path.join(self.d, f))
        q = subprocess.run(["node", "tests/site/check_beta_odds.mjs"], cwd=self.d, capture_output=True, text=True); self.assertEqual(q.returncode, 0, q.stdout[-1500:] + q.stderr[-500:])

    def test_today(self):
        """on the board the file was made from, a man's numbers don't move; a second run has nothing to do"""
        files, why = self.go(); page = load(ROOT, R.PAGE)
        for p in POS if files else ():
            f = page["pos"][p]["fields"]; j = f.index("sc"); a, b = ([[v for i, v in enumerate(r) if i != j] for r in x["pos"][p]["rows"]] for x in (page, files[R.PAGE])); self.assertEqual(a, b, p); self.assertTrue(all(y[j] == x[j] or not x[j] for x, y in zip(page["pos"][p]["rows"], files[R.PAGE]["pos"][p]["rows"])), p)
            self.assertEqual({k: v for k, v in load(ROOT, R.FIT)["pos"][p].items()}, files[R.FIT]["pos"][p], p)
        self.node(); again, why = self.go(); self.assertIsNone(again); self.assertIn("nothing moved", why)

    def test_a_moved_board_gives_the_whole_rebuilds_numbers(self):
        self.move(); files, why = self.go(); self.assertIn("Newly Listed", why); self.assertIn("gone", why); say, real, LB.say = LB.say, LB.live, lambda *a: None
        def live(p): x = load(self.d, f"data/predraft-{p.lower()}.json"); f = pd.DataFrame(x["rows"], columns=x["fields"]); f["pick"] = f.pk.where(f.pk.notna(), f.bd).astype(float); return f[f.pick.notna()].reset_index(drop=True), x
        try:
            LB.live = live
            for p in POS:
                T = LB.position(p); T = T[T.yr == self.C].set_index("name"); L = rows(files[R.PAGE]["pos"][p], self.C); self.assertEqual({r["n"] for r in L}, set(T.index), p); was = {r["n"]: r for r in rows(load(ROOT, R.PAGE)["pos"][p], self.C)}
                for r in L:
                    t = T.loc[r["n"]]
                    for k, c, room in (("h", "p_head", .1), ("s", "p_second", .1), ("t", "p_top", .1), ("any", "p_any", .1), ("slot", "slot", .1), ("pb", "projected", .051), ("pi", "if_plays", .051), ("pl", "plays", .1), ("x", "points", .0051)): self.assertTrue(-.002 - (.051 if k in ("pb", "pi", "x") else 0) <= t[c] - r[k] < room + .002, (p, r["n"], k, r[k], t[c]))
                    for q, k in (("b", "b6"), ("c", "c6")): self.assertTrue(all(-.002 <= t[f"{q}{i + 1}"] - v < 1.002 for i, v in enumerate(r[k])), (p, r["n"], k))
                    self.assertEqual(r["tier"], t["tier"], (p, r["n"]))
                self.assertGreaterEqual(sum(r["n"] in was and r["h"] != was[r["n"]]["h"] for r in L), 3, p); self.assertEqual([r["us"] for r in sorted(L, key=lambda r: (-T.points[r["n"]], -T.p_head[r["n"]], r["pk"]))], list(range(1, len(L) + 1)), p); self.assertEqual(sorted(r["dk"] for r in L), list(range(1, len(L) + 1)), p)
                self.assertEqual({m["tier"]: m["now"][str(self.C)] for m in files[R.PAGE]["pos"][p]["matrix"]}, {m["tier"]: sum(r["tier"] == m["tier"] for r in L) for m in files[R.PAGE]["pos"][p]["matrix"]}, p)
        finally: LB.say, LB.live = say, real
        self.node()

    def draft(self, whole):
        for p in POS: shutil.copy(os.path.join(POST, f"predraft-{p.lower()}.json"), os.path.join(self.d, "data"))
        x = load(POST, "draft_latest.json"); save(self.d, "draft_latest.json", dict(x, **({} if whole is None else {"whole": whole})))

    def test_the_draft(self):
        """under way: nothing moves. All in: real picks, nobody undrafted, a back's Day 3 rule at its edge and not faded in"""
        if load(POST, "draft_latest.json")["season"] != self.C: self.skipTest("the made-up draft is another class's: tests/site/fixtures/make_postdraft.py")
        for w in (False, None):      # None: a file from before `whole` was written, with no Round 7 in it
            self.draft(w); files, why = self.go(); self.assertIsNone(files, w); self.assertIn("isn't all in", why)
        self.draft(True); files, _ = self.go(); files = files or {f: load(self.d, f) for f in (R.PAGE, R.FIT)}; d = load(POST, "draft_latest.json")["picks"]      # nothing to do when the page has this very draft
        for p in POS:
            L = rows(files[R.PAGE]["pos"][p], self.C); self.assertEqual(sorted(r["pk"] for r in L), sorted(v["pick"] for k, v in d.items() if k.endswith(f"|{p}")), p); self.assertTrue(all(r["rd"] for r in L), p); self.assertEqual(files[R.FIT]["pos"][p]["more"], {}, p)
            for y in (2023, 2025, 2026): self.assertEqual(rows(files[R.PAGE]["pos"][p], y), rows(load(ROOT, R.PAGE)["pos"][p], y), (p, y))
        self.assertIn("Made Up Receiver", [r["n"] for r in rows(files[R.PAGE]["pos"]["WR"], self.C)]); self.node()
        P = files[R.FIT]["pos"]["RB"]; f = lambda k, st: R.position("RB", dict(current=dict(season=self.C), fields=["n", "yr", "pk", "bd", "rd", "rk", "rs", "nf", "st", "ph", "tier"], rows=[["A", self.C, k if st == "final" else None, None if st == "final" else k, 4 if st == "final" else None, 1, 9.0, 1, st, 1.0, "x"]]), files[R.PAGE], P, {})[0][0][6]
        self.assertGreater(f(105, "final"), f(105, "proj")); self.assertLess(f(106, "final"), f(106, "proj"))

    def test_the_next_class(self):
        """the live files go on to a class the page hasn't had: it goes on top, the one before keeps its rows"""
        was = load(self.d, R.PAGE)
        for p in POS:
            f = f"data/predraft-{p.lower()}.json"; x = load(ROOT, f); k = x["fields"].index("yr"); b, q, st = (x["fields"].index(i) for i in ("bd", "pk", "st")); x["rows"] = [[self.C + 1 if i == k else (r[b] if r[q] is None else r[q]) if i == b else None if i == q else "proj" if i == st else v for i, v in enumerate(r)] for r in x["rows"] if r[k] == self.C]; x["current"].update(season=self.C + 1, phase="projected"); save(self.d, f, x)
        files, _ = self.go(); new = files[R.PAGE]; self.assertEqual(new["season"], self.C + 1)
        for p in POS: self.assertEqual(rows(new["pos"][p], self.C), rows(was["pos"][p], self.C), p); self.assertEqual(new["pos"][p]["rows"][0][1], self.C + 1); self.assertIn(str(self.C), new["pos"][p]["matrix"][0]["now"]); self.assertIn(str(self.C + 1), new["pos"][p]["matrix"][0]["now"])
        self.node()

    def test_it_stops(self):
        """each fault on its own: a reason, and the three files as they were"""
        def page(fn): x = load(self.d, R.PAGE); fn(x); save(self.d, R.PAGE, x)
        def fit(fn): x = load(self.d, R.FIT); fn(x); save(self.d, R.FIT, x)
        def cur(p, **k): f = f"data/predraft-{p.lower()}.json"; x = load(self.d, f); x["current"].update(k); save(self.d, f, x)
        first = lambda x, p: x["pos"][p]["rows"][0]
        for name, do, why in (("weights of another build", lambda: fit(lambda x: x.update(of="old")), "one build"), ("weights a little off", lambda: fit(lambda x: x["pos"]["TE"]["two"]["marks"]["12"].update(int=0.0)), "don't give"), ("the back's score off", lambda: fit(lambda x: x["pos"]["RB"]["two"]["score"].update(int=0.0)), "don't give"),
                              ("a row changed by hand", lambda: page(lambda x: first(x, "QB").__setitem__(6, 99.0)), "don't give"), ("a man without inputs", lambda: fit(lambda x: x["pos"]["WR"]["who"].pop(next(iter(x["pos"]["WR"]["who"])))), "not in the weights"), ("one position on an older board", lambda: cur("QB", board="2026-12-21"), "one class on one board"),
                              ("one position a class ahead", lambda: cur("QB", season=self.C + 1), "one class on one board"), ("the live files a class behind", lambda: [cur(p, season=self.C - 1) for p in POS], "past it"), ("one name twice", lambda: self.change("RB", lambda q, i: dict(q, n="Same Name") if i < 2 else q), "twice"),
                              ("no board at all", lambda: self.change("TE", lambda q, i: dict(q, bd=None, pk=None)), "nobody")):
            for f in FILES: shutil.copy(os.path.join(ROOT, f), os.path.join(self.d, f))
            do(); was = [open(os.path.join(self.d, f)).read() for f in (R.PAGE, R.FIT, R.CASES)]
            with self.assertRaisesRegex(R.Stop, why, msg=name): self.go()
            q = subprocess.run([sys.executable, "-W", "ignore", R.__file__, self.d], capture_output=True, text=True) if name == "one name twice" else None
            if q: self.assertNotEqual(q.returncode, 0); self.assertIn("::error::", q.stderr)
            self.assertEqual(was, [open(os.path.join(self.d, f)).read() for f in (R.PAGE, R.FIT, R.CASES)], name); self.assertFalse([f for f in os.listdir(os.path.join(self.d, "data")) if f.endswith(".next")])


if __name__ == "__main__": unittest.main(verbosity=1)
