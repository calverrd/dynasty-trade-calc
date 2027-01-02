"""The 2.0 odds in the files every page reads (scripts/predraft/site_two.py -> data/two): written as they should be, and refused when the two models' files don't fit together. python3 tests/predraft/test_site_two.py"""
import json, os, re, shutil, sys, tempfile, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft")); import site_two as T
IN = [f"data/predraft-{p}.json" for p in ("wr", "rb", "te", "qb")] + ["data/prospects-beta.json", "data/rookies-beta.json", "data/rookie-y2.json", "model-facts.js"]
ALL = ("prospect", "rookie", "pick", "season")


class Files(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d); os.makedirs(f"{self.d}/data/two")
        for f in IN + T.OUT: shutil.copy(os.path.join(ROOT, f), os.path.join(self.d, f))

    def J(self, f): return json.load(open(os.path.join(self.d, f), encoding="utf-8"))

    def edit(self, f, fn): d = self.J(f); fn(d); json.dump(d, open(os.path.join(self.d, f), "w", encoding="utf-8"))

    def turn(self, **to):
        p = os.path.join(self.d, "model-facts.js"); s = open(p, encoding="utf-8").read(); a = re.search(r'"use": \{[^}]*\}', s); use = {**json.loads(a.group(0)[7:]), **to}; open(p, "w", encoding="utf-8").write(s.replace(a.group(0), f'"use": {json.dumps(use)}', 1))

    def col(self, f, pos=None): d = self.J(f); return (d["pos"][pos] if pos else d)["fields"].index

    def refused(self, word):
        """stops with a word about it, and leaves the files that are up as they were"""
        was = {f: open(os.path.join(self.d, f)).read() for f in T.OUT}
        with self.assertRaises(AssertionError) as e: T.main(self.d)
        self.assertIn(word, str(e.exception)); self.assertEqual(was, {f: open(os.path.join(self.d, f)).read() for f in T.OUT})

    def test_on_disk(self): self.assertEqual(T.main(ROOT, check=True), 0)

    def test_copied(self):
        """every man of 2.0's file has his odds, tier and projection in the page's file; the original model's odds are nowhere in it"""
        P = self.J("data/prospects-beta.json"); held = P["held"] or []; n = 0
        for p, (h, s) in T.ODDS.items():
            two, old = self.J(f"data/two/{p.lower()}.json"), self.J(f"data/predraft-{p.lower()}.json"); v = P["pos"][p]; by = {(r["yr"], r["n"]): r for r in (dict(zip(two["fields"], x)) for x in two["rows"])}; self.assertEqual(len(two["rows"]), len(old["rows"]))
            for g in (dict(zip(v["fields"], x)) for x in v["rows"]): r = by.pop((g["yr"], g["n"])); n += 1; self.assertEqual((r[h], r[s], r["pe"], r["tier"]), (g["h"], g["s"], g["t"], g["tier"]), g["n"])
            for r in by.values(): self.assertEqual((r[h], r[s], r["tier"]), (None, None, None), r["n"])
            self.assertTrue(set(held) <= {k[0] for k in by}, (p, held))      # a class held back is there, without odds
        self.assertGreater(n, 900)

    def test_rookies(self):
        """this season's rookies on Rookies 2.0; the two classes before them as they were"""
        old, two, new = self.J("data/rookie-y2.json"), self.J("data/two/rookies.json"), self.J("data/rookies-beta.json"); S = old["season"]; n = 0
        for p in T.POS:
            O, G = {(x["yr"], x["n"]): x for x in old["pos"][p]["players"]}, {r[new["pos"][p]["fields"].index("n")]: dict(zip(new["pos"][p]["fields"], r)) for r in new["pos"][p]["rows"] if r[new["pos"][p]["fields"].index("yr")] == S}
            for x in two["pos"][p]["players"]:
                if x["yr"] == S: g = G[x["n"]]; n += 1; self.assertEqual((x["now"], x["pd"], x["tier"], x["two"]), (g["h"], g["dd"], g["tier"], 1))
                else: o = O[(x["yr"], x["n"])]; self.assertEqual({k: v for k, v in x.items() if k != "ptier"}, {k: v for k, v in o.items() if k not in ("bl", "ptier")})
        self.assertGreater(n, 30)

    def test_a_man_twice(self): self.edit("data/prospects-beta.json", lambda d: d["pos"]["RB"]["rows"].append(d["pos"]["RB"]["rows"][0])); self.refused("twice")

    def test_another_pick(self):
        i = self.col("data/prospects-beta.json", "WR"); self.edit("data/prospects-beta.json", lambda d: next(r for r in d["pos"]["WR"]["rows"] if r[i("yr")] == d["done"]).__setitem__(i("pk"), 250)); self.refused("pick")

    def test_a_man_2_0_lacks(self):
        """a man with odds in the old file and no row in 2.0's would lose his odds and tier without a word; only the fullbacks and a class held back may"""
        i = self.col("data/prospects-beta.json", "WR"); self.edit("data/prospects-beta.json", lambda d: d["pos"]["WR"]["rows"].remove(next(r for r in d["pos"]["WR"]["rows"] if r[i("yr")] == d["done"] + 2))); self.refused("lose theirs")

    def test_another_place_on_the_boards(self):
        """before the draft a prospect's place on the boards is his pick"""
        for p, f in (("RB", "pk"), ("WR", "rk")):
            self.setUp(); i = self.col("data/prospects-beta.json", p); self.edit("data/prospects-beta.json", lambda d: next(r for r in d["pos"][p]["rows"] if r[i("yr")] == 2027 and r[i("rd")] is None).__setitem__(i(f), 250)); self.refused("in one file")

    def test_a_man_the_page_lacks(self):
        i = self.col("data/prospects-beta.json", "TE")("n"); self.edit("data/prospects-beta.json", lambda d: d["pos"]["TE"]["rows"][0].__setitem__(i, "Nobody Atall")); self.refused("Nobody Atall")

    def test_another_result(self):
        i = self.col("data/prospects-beta.json", "QB"); self.edit("data/prospects-beta.json", lambda d: next(r for r in d["pos"]["QB"]["rows"] if r[i("yr")] == d["done"] and r[i("tier")]).__setitem__(i("b2s"), 99)); self.refused("2.0's file")

    def test_marks_apart(self):
        p = os.path.join(self.d, "model-facts.js"); s = open(p, encoding="utf-8").read(); i = s.index('"two": {\n'); j = s.index('"RB": { "hit": 14', i); open(p, "w", encoding="utf-8").write(s[:j] + s[j:].replace('"hit": 14', '"hit": 15', 1)); self.refused("marks")

    def test_counts_missing(self):
        """a class whose three seasons are over with no season counts at 2.0's marks (found in the January rehearsal: it ended in a TypeError)"""
        f = "data/predraft-rb.json"; c = self.col(f); self.edit(f, lambda d: [r.__setitem__(c("sc2"), None) for r in d["rows"] if r[c("yr")] == 2023]); self.refused("run the model builder")

    def test_a_season_behind(self):
        """2.0 refit with the newest season in, the builders not run yet: the page would call its newest finished class unfinished"""
        self.edit("data/predraft-te.json", lambda d: d.update(lcs=d["lcs"] - 1)); self.refused("run the model builders")

    def test_a_rookie_missing(self):
        i = self.col("data/rookies-beta.json", "WR")("yr"); S = self.J("data/rookie-y2.json")["season"]; self.edit("data/rookies-beta.json", lambda d: d["pos"]["WR"]["rows"].remove(next(r for r in d["pos"]["WR"]["rows"] if r[i] == S))); self.refused("not in")

    def test_half_turned(self):
        for k in ALL: self.setUp(); self.turn(**{k: "two" if T.model_facts.load(os.path.join(ROOT, "model-facts.js"))["use"][k] == "one" else "one"}); self.refused("turn together")

    def test_a_held_class_stops_the_switch(self):
        self.edit("data/prospects-beta.json", lambda d: d.update(held=[self.J("data/rookie-y2.json")["season"] - 2])); self.turn(**{k: "two" for k in ALL}); self.refused("held back")
        self.edit("data/prospects-beta.json", lambda d: d.update(held=[])); self.refused("lose theirs")      # "not held" in words only: its men still have no row
        self.edit("data/prospects-beta.json", self.opened); self.assertEqual(T.main(self.d), 0)

    def opened(self, d):
        """the class with a row for every man, in the shape of the class after it (made-up odds)"""
        y = self.J("data/rookie-y2.json")["season"] - 2; mended = T.mended.FULLBACKS
        for p in T.POS:
            o, v = self.J(f"data/predraft-{p.lower()}.json"), d["pos"][p]; G = v["fields"]; like = dict(zip(G, next(r for r in v["rows"] if r[G.index("yr")] == y + 1))); there = {r[G.index("n")] for r in v["rows"] if r[G.index("yr")] == y}
            for x in (dict(zip(o["fields"], r)) for r in o["rows"]):
                if x["yr"] == y and x["n"] not in there and (x["n"], y) not in mended: v["rows"].append([{**like, **{k: x.get(k) for k in G if k in ("n", "yr", "pk", "rd", "rk", "ed", "bo")}, "ms": None}[k] for k in G])

    def test_opening_weekend(self):
        """the Year 2-3 file is on the new season from its first game, Rookies 2.0 from its first finished week: nothing is written in between, and the run stays green"""
        was = {f: open(os.path.join(self.d, f)).read() for f in T.OUT}; self.edit("data/rookie-y2.json", lambda d: d.update(season=d["season"] + 1)); self.assertEqual(T.main(self.d), 0); self.assertEqual(was, {f: open(os.path.join(self.d, f)).read() for f in T.OUT})

    def test_draft_weekend(self):
        """the old files have 40 real picks and 2.0's file still has the boards' places: nothing is written and the run stays green until the draft is whole; then a pick that differs stops it"""
        C, f = self.J("data/prospects-beta.json")["season"], "data/predraft-wr.json"; was = {f: open(os.path.join(self.d, f)).read() for f in T.OUT}; n = self.J("data/prospects-beta.json"); G = n["pos"]["WR"]["fields"]; who = next(r for r in n["pos"]["WR"]["rows"] if r[G.index("yr")] == C)
        def picks(d): F = d["fields"]; r = next(r for r in d["rows"] if r[F.index("yr")] == C and r[F.index("n")] == who[G.index("n")]); r[F.index("pk")] = who[G.index("pk")] + 7; d["current"].update(phase="final")
        self.edit(f, picks); same = lambda: self.assertEqual(was, {f: open(os.path.join(self.d, f)).read() for f in T.OUT})
        for d in (None, {"season": C - 1, "picks": {"a": {"rd": 7}}}, {"season": C, "whole": False, "picks": {"a": {"rd": 7}}}, {"season": C, "picks": {"a": {"rd": 3}}}):
            if d: json.dump(d, open(os.path.join(self.d, "draft_latest.json"), "w"))
            self.assertEqual(T.main(self.d), 0, d); same()
        json.dump({"season": C, "whole": True, "picks": {}}, open(os.path.join(self.d, "draft_latest.json"), "w")); self.refused("in the other")
        # 2.0's file holds real picks: it's never waiting again, whatever draft_latest.json says the day after
        def made(d): F = d["pos"]["WR"]["fields"]; next(r for r in d["pos"]["WR"]["rows"] if r[F.index("yr")] == C)[F.index("rd")] = 1
        self.edit("data/prospects-beta.json", made)
        for d in ({"season": C, "whole": False, "picks": {}}, {"season": C + 1, "whole": False, "picks": {}}): json.dump(d, open(os.path.join(self.d, "draft_latest.json"), "w")); self.assertEqual(T.waits(self.d), "")

    def test_pick_odds(self):
        """the table is the lab's while it's the lab's run; pick-odds.yml writes a new one (the class of 2024, a corrected season) without touching the lab's copy, and then it has to be whole and say what it was counted on (Fable, Jan 1 2027: the daily check would have gone red)"""
        d, lab = self_read("data/two/pick-odds.json"), self_read("scripts/backtests/swap_check/pick_odds_two.json"); self.whole(d)
        if d["built"] == lab["built"]: self.assertEqual(d, lab)
        for bad in (dict(d, sf=d["sf"][:-1]), dict(d, sf=[[*d["sf"][0][:2], 99, 99, 99], *d["sf"][1:]]), dict(d, classes=[2011, d["classes"][1] - 1]), dict(d, definitions=dict(d["definitions"], hit=dict(d["definitions"]["hit"], RB=15)))):
            with self.assertRaises(AssertionError): self.whole(bad)

    def whole(self, d):
        F = T.model_facts.load(os.path.join(ROOT, "model-facts.js"))["two"]["pick"]; done = self_read("data/prospects-beta.json")["done"]; self.assertEqual(d["classes"], [2011, done]); self.assertGreaterEqual(d["seasonsThrough"], done + 2)
        self.assertEqual(d["definitions"]["hit"], {p: F[p]["hit"] for p in d["definitions"]["hit"]})
        for k in ("sf", "oneQb"):
            R = d[k]; self.assertEqual([r[0] for r in R], [1, 5, 9, 13, 19, 25, 37, 49]); self.assertTrue(all(abs(sum(r[2:5]) - 100) <= 1 for r in R), k); self.assertEqual([r[2] for r in R], sorted((r[2] for r in R), reverse=True), k)


def self_read(f): return json.load(open(os.path.join(ROOT, f), encoding="utf-8"))


if __name__ == "__main__": unittest.main()
