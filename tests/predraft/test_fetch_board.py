#!/usr/bin/env python3
"""scripts/predraft/fetch_board.py reads the big board's position pages in both column orders it has used.

Dec 21, 2026: the site moved the school ahead of the position rank, the reader took schools for names, and its own
overlap check refused the page, so the board stayed at Dec 14. The rows below are a few real ones from that page.
  1. school before POSn (now) and school after it (to Dec 14) give the same players, ranks and schools;
  1b. the initials the new page has between the rank and the name are never a name (the first fix read a page summary that left them out, and found nobody on Dec 24);
  2. the trend's number at the end of a row is never the next row's rank; &, ( ), hyphens and accents survive;
  3. two players from one school are both read (the old reader dropped the second as a repeat);
  4. main() writes a good page, and still refuses one whose names don't match the board on disk, with exit code 1;
  5. a number that isn't the overall rank (a class rank, an age, a grade), one position's page gone stale and ranks given twice are refused; two men of one name and a new spelling are named.
Reads no network and writes only in a temporary folder. Usage: python3 tests/predraft/test_fetch_board.py
"""
import json, os, sys, tempfile, unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import fetch_board as fb  # noqa: E402

ROWS = [(1, "Jeremiah Smith", "Ohio State"), (5, "Charlie Becker", "Indiana"), (26, "Nick Marsh", "Indiana"), (53, "Ryan Coleman-Williams", "Alabama"),
        (102, "Mario Craver", "Texas A&amp;M"), (546, "Lynn Wyche-El", "Youngstown State"), (897, "Maleek Huggins", "Miami (OH)"), (950, "José O'Neal Jr.", "San José State")]


def page(rows, pos="WR", new=True, initials=True):
    ini = lambda n: "".join(w[0] for w in n.replace("-", " ").split())[:2].upper()   # what stands in for the photo: "TG"
    out = ["<html><script>var x = 'WR1';</script><table><tr><th>Overall</th><th>Player</th><th>School</th><th>Position Rank</th></tr>"]
    for k, (rank, name, school) in enumerate(rows, 1):
        sch, pr = f'<td><img alt="logo"><span>{school}</span></td>', f"<td><b>{pos}{k}</b></td>"
        out.append(f'<tr><td>{rank}</td><td>' + (f'<span>{ini(name)}</span><img alt="" src="p.webp">' if new and initials else "") + f'<a href="/p/{k}">{name}</a></td>' + (sch + pr if new else pr + sch)
                   + f"<td>6′3″</td><td>216 lb</td><td>Junior</td><td>{rank + .4}</td><td>▲ <i>{k + 2}</i></td><td></td></tr>")
    return "".join(out) + "</table></html>"


class Reader(unittest.TestCase):
    def test_both_orders(self):
        want = [(n, r, k, s.replace("&amp;", "&")) for k, (r, n, s) in enumerate(ROWS, 1)]
        for new, ini in ((True, True), (True, False), (False, False)):
            got = [(p["n"], p["rank"], p["posrank"], p["school"]) for p in fb.parse(page(ROWS, new=new, initials=ini), "WR")]
            self.assertEqual(got, want, f"school {'first' if new else 'last'}, initials {ini}")

    def test_the_page_as_it_is(self):
        """Three rows' text in the order the live tight end page has it (Dec 24, read in a browser): initials that look like a position (Rocky Beers, Willie Rodriguez), a three-letter school"""
        rows = [("25", "TG", "TreyDez Green", "LSU", "TE1", "6′7″", "237 lb", "29.4", "▼ 1"), ("140", "RB", "Rocky Beers", "Oklahoma", "TE6", "6′5″", "240 lb", "135.9", "▲ 82"), ("157", "WR", "Willie Rodriguez", "Kentucky", "TE8", "6′4″", "249 lb", "148.9", "▲ 3")]
        html = "".join("<article><div><span>" + "</span><div>".join(r[:5]) + "</div></div><dl><dt>Ht</dt><dd>" + r[5] + "</dd><dt>Wt</dt><dd>" + r[6] + "</dd><dt>Class</dt><dd>Junior</dd><dt>Avg</dt><dd>" + r[7] + "</dd><dt>Trend</dt><dd>" + r[8] + "</dd></dl></article>" for r in rows)
        self.assertEqual([(p["rank"], p["n"], p["school"], p["posrank"]) for p in fb.parse(html, "TE")], [(25, "TreyDez Green", "LSU", 1), (140, "Rocky Beers", "Oklahoma", 6), (157, "Willie Rodriguez", "Kentucky", 8)])
        self.assertEqual(fb.parse(html, "RB") + fb.parse(html, "WR"), [])

    def test_other_positions_ignored(self):
        self.assertEqual(fb.parse(page(ROWS), "TE"), [])

    def run_main(self, names, disk, year=None):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "data")); out = os.path.join(d, "data", "board-consensus.json")
            json.dump({"draft_class": 2027, "board_date": "2026-12-14", "players": [dict(n=n, pos=list(fb.POS)[(i - 1) % 4], rank=i, posrank=(i + 3) // 4, school="") for i, n in enumerate(disk, 1)]}, open(out, "w"))
            for j, pos in enumerate(fb.POS):
                rows = [(4 * i + j + 1, n, "Ohio State") for i, n in enumerate(names[j::4])]
                open(os.path.join(d, f"{pos.lower()}.html"), "w", encoding="utf-8").write(page(rows, pos))
            with mock.patch.object(sys, "argv", ["fetch_board.py", d, f"--from-dir={d}", *([f"--year={year}"] if year else [])]), mock.patch("builtins.print"):
                self.code = fb.main()
            return json.load(open(out))

    def test_writes_and_refuses(self):
        abc = "abcdefghijklmnopqrstuvwxyz"
        names = [f"Pat {abc[i // 26].upper()}{abc[i % 26]}son" for i in range(120)]
        good = self.run_main(names, names[:100])
        self.assertEqual((len(good["players"]), good["counts"], good["players"][0]["school"]), (120, dict(QB=30, RB=30, WR=30, TE=30), "Ohio State"))
        self.assertNotEqual(good["board_date"], "2026-12-14"); self.assertFalse(self.code)
        bad = self.run_main(names, [n.replace("Pat", "Sam") for n in names])       # nobody on the page is on the board we have
        self.assertEqual((bad["board_date"], len(bad["players"]), self.code), ("2026-12-14", 120, 1))
        new = self.run_main(names, [n.replace("Pat", "Sam") for n in names], year=2028)       # the same page as the first board of the next class
        self.assertEqual((new["draft_class"], len(new["players"]), bool(self.code)), (2028, 120, False))

    def test_the_numbers(self):
        disk = json.load(open(os.path.join(ROOT, "data", "board-consensus.json")))["players"]; real = lambda: [dict(p) for p in disk]
        self.assertEqual(fb.problems(real(), {"players": real()}), ([], []))      # the board we have passes
        def stops(word, fn, prev=None):
            L = fn(real()); out = fb.problems(L, {"players": real() if prev is None else prev})[0]; self.assertTrue(out and any(word in x for x in out), (word, out))
        for name, f in (("his place in his position", lambda p: p["posrank"]), ("an age", lambda p: 20 + p["posrank"] % 4), ("a grade", lambda p: 99 - p["posrank"] // 3)):
            stops("isn't one" if name != "his place in his position" else "more than one man", lambda L, f=f: [{**p, "rank": f(p)} for p in L])
            if name != "his place in his position": stops("isn't one", lambda L, f=f: [{**p, "rank": f(p)} if p["pos"] == "TE" else p for p in L])      # on one page only
        stops("TE: only", lambda L: [{**p, "n": p["n"] + "x"} if p["pos"] == "TE" else p for p in L])      # four fifths of all names still come back
        for f in (lambda p: 27, lambda p: 1 + (p["posrank"] > 9) + (p["posrank"] > 30)):      # one number for everybody, and the round or day he may go in: in order, so only the count of men shows it (Neon, Jan 2 2027)
            stops("more than one man", lambda L: [{**p, "rank": f(p)} for p in L])
        stops("more than one man", lambda L: L + [dict(n=f"New Man{chr(97 + i)}", pos="K", rank=disk[i]["rank"], posrank=i + 1, school="") for i in range(fb.MAX_TWICE + 1)])
        self.assertEqual(fb.problems(real() + [dict(n="New Man", pos="K", rank=disk[0]["rank"], posrank=1, school="")], {"players": real()})[0], [])
        L = [p for p in real() if p["pos"] == "WR"]; i = next(i for i, p in enumerate(real()) if p["n"] == sorted(L, key=lambda p: p["posrank"])[1]["n"]); M = real(); M[i]["rank"] = min(p["rank"] for p in L)
        self.assertEqual(fb.problems(M, {"players": real()})[0], [])      # two receivers level on the whole board
        qb = [p["n"] for p in disk if p["pos"] == "QB"]; self.assertEqual(fb.problems([p for p in real() if p["n"] not in qb[::5] + qb[1::5]], {"players": real()})[0], [])      # two in five quarterbacks back to school
        a, b = next(p for p in disk if p["pos"] == "WR"), next(p for p in disk if p["pos"] == "TE")
        L = [{**p, "n": a["n"]} if p["n"] == b["n"] else p for p in real()]; self.assertTrue(any("two men called" in x and "WR" in x and "TE" in x for x in fb.problems(L, {"players": real()})[1]))
        L = [{**p, "n": "Jay " + p["n"].split(" ", 1)[1]} if p["n"] == a["n"] else p for p in real()]; self.assertTrue(any("new spelling" in x and a["n"] in x for x in fb.problems(L, {"players": real()})[1]))

    def test_two_men_of_one_name(self):
        """sync_boards.py gives each the rank of his own position, and a nickname only at the position it is for"""
        import sync_boards as sb
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "data")); W = lambda f, x: json.dump(x, open(os.path.join(d, "data", f), "w")); P = lambda n, pos, r, k: dict(n=n, pos=pos, rank=r, posrank=k, school="")
            W("board-consensus.json", {"board_date": "2027-01-04", "players": [P("Mike Brown", "WR", 20, 3), P("Mike Brown", "TE", 90, 5), P("Hollywood Smothers", "RB", 60, 7), P("New Guy", "QB", 9, 1)]})
            W("wr-board.json", {"wr": [dict(name="Mike Brown")]}); W("te-board.json", {"players": [dict(name="Mike Brown")]}); W("rb-board.json", {"players": [dict(name="Daylan Smothers"), dict(name="Mike Brown", rank=4)]}); W("qb-board.json", {"players": []})
            with mock.patch.object(sb, "ROOT", d), mock.patch("builtins.print"): sb.main()
            R = lambda f, k="players": [(p["name"], p["rank"], p.get("posrank")) for p in json.load(open(os.path.join(d, "data", f)))[k]]
            self.assertEqual((R("wr-board.json", "wr"), R("te-board.json"), R("rb-board.json"), R("qb-board.json")), ([("Mike Brown", 20, 3)], [("Mike Brown", 90, 5)], [("Daylan Smothers", 60, 7), ("Mike Brown", None, None)], [("New Guy", 9, 1)]))


if __name__ == "__main__":
    unittest.main()
