"""The weekly snapshot of the class before its draft (scripts/predraft/snapshot_predraft.py) holds what the pages say, the old models' odds and Prospects 2.0's. python3 tests/predraft/test_snapshot.py (no network, writes only to a scratch folder)"""
import datetime, glob, json, os, shutil, subprocess, sys, tempfile, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); FILES = [f"data/predraft-{p}.json" for p in ("wr", "rb", "te", "qb", "b2s")] + ["data/prospects-beta.json"]
SAVED, = glob.glob(os.path.join(ROOT, "tests/site/fixtures/board-????"))      # a board nobody has drafted from, so the test holds after the draft as well


class Snapshot(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d); os.makedirs(f"{self.d}/data")
        for f in FILES: shutil.copy(os.path.join(SAVED, f), os.path.join(self.d, f))
        self.year = self.J("data/predraft-wr.json")["current"]["season"]

    def J(self, f): return json.load(open(os.path.join(self.d, f)))

    def edit(self, f, fn): d = self.J(f); fn(d); json.dump(d, open(os.path.join(self.d, f), "w"))

    def run_(self, *a):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/predraft/snapshot_predraft.py"), self.d, *a], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr); p = f"{self.d}/data/archive/predraft-snapshots/{self.year}"
        return r.stdout, [json.load(open(f"{p}/{f}")) for f in sorted(os.listdir(p))] if os.path.isdir(p) else []

    def test_both_models(self):
        out, (s,) = self.run_(); P = self.J("data/prospects-beta.json"); n = 0; self.assertEqual((s["class"], s["two"]["version"], s["two"]["board"]), (self.year, P["version"], P["board"])); by = {(r["pos"], r["n"]): r for r in s["two"]["rows"]}
        for p, v in P["pos"].items():
            self.assertEqual(s["two"]["marks"][p], [v["second"], v["head"], v["top"]])
            for r in (dict(zip(v["fields"], x)) for x in v["rows"]):
                if r["yr"] == self.year: n += 1; w = by[(p, r["n"])]; self.assertEqual({k: r[k] for k in w if k != "pos"}, {k: w[k] for k in w if k != "pos"}); self.assertEqual(set(w), {"pos", "n", "pk", "tier", "h", "s", "t", "any", "pb", "pl", "pi", "slot", "b6", "c6", "us"})
        self.assertTrue(n == len(by) >= 40, (n, len(by))); self.assertGreaterEqual(len(s["rows"]), 40); self.assertTrue(all(r["pos"] in ("WR", "RB", "TE", "QB") and "tier" in r for r in s["rows"]))

    def test_once_a_week(self):
        self.run_(); out, L = self.run_(); self.assertIn("not due", out); self.assertEqual(len(L), 1); p = f"{self.d}/data/archive/predraft-snapshots/{self.year}"; f, = os.listdir(p)
        os.rename(f"{p}/{f}", f"{p}/{datetime.date.fromisoformat(f[:-5]) - datetime.timedelta(7)}.json"); self.assertEqual(len(self.run_()[1]), 2)

    def test_after_the_draft_nothing(self):
        for p in ("wr", "rb", "te", "qb"): self.edit(f"data/predraft-{p}.json", lambda d: d["current"].update(phase="final"))
        out, L = self.run_("--force"); self.assertIn("nothing written", out); self.assertEqual(L, [])

    def test_two_missing_broken_or_on_another_class(self):
        self.edit("data/prospects-beta.json", lambda d: d.update(season=self.year - 1)); out, (s,) = self.run_("--force"); self.assertIsNone(s["two"]); self.assertIn("not in this snapshot", out); self.assertTrue(s["rows"])
        self.edit("data/prospects-beta.json", lambda d: d["pos"]["WR"]["fields"].remove("pb")); out, (s,) = self.run_("--force"); self.assertIsNone(s["two"]); self.assertIn("not read", out); self.assertTrue(s["rows"])
        os.remove(f"{self.d}/data/prospects-beta.json"); out, (s,) = self.run_("--force"); self.assertIsNone(s["two"]); self.assertIn("not read", out); self.assertTrue(s["rows"])


if __name__ == "__main__": unittest.main()
