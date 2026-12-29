"""Self-test of scripts/drafts/draft_night.py on made-up experts' files (no network): the two orders by hand, and every way the file can be wrong leaves the one already written alone.
usage: python3 tests/site/check_draft_night_file.py [repo root]"""
import csv, io, json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."); SCRIPT = f"{ROOT}/scripts/drafts/draft_night.py"
res = []; ok = lambda c, n, x="": (res.append(bool(c)), print(("ok   " if c else "FAIL ") + n + ("" if c else f" :: {x}"[:600])))
T = tempfile.mkdtemp(); os.makedirs(f"{T}/data"); os.makedirs(f"{T}/scripts/drafts"); shutil.copy(f"{ROOT}/scripts/drafts/draft_night_fit.json", f"{T}/scripts/drafts/"); FIT = json.load(open(f"{T}/scripts/drafts/draft_night_fit.json"))
POS = ["QB", "RB", "WR", "TE"]; cls = [(POS[i % 4], f"Rookie Man{chr(97 + i // 26)}{chr(97 + i % 26)}" + (" Jr." if i == 5 else "")) for i in range(60)]
json.dump({"pos": {p: {"fields": ["yr", "n"], "rows": [[2027, n.replace(" Jr.", "")] for q, n in cls if q == p] + [[2026, f"Old {p}"]] + [[2026, "Last Years " + n.replace(" Jr.", "")] for q, n in cls if q == p]} for p in POS}}, open(f"{T}/data/prospects-beta.json", "w"))
F = ["fp_page", "page_type", "ecr_type", "player", "id", "pos", "ecr", "scrape_date"]
def sheet(day, men=cls, sf=True, rk=True, cols=F, drop=0, opday=None):
    """The one-QB rookie page in the order of `men`, and the superflex page with the QBs first, veterans mixed in, rows shuffled, a kicker and a man with no rank that don't count."""
    rows = [dict(page_type="dynasty-rk", player=n, id=str(i), pos=p, ecr=str(i + 1.5)) for i, (p, n) in enumerate(men)] if rk else []
    if sf: rows += [dict(page_type="dynasty-op", player=n, id=str(i), pos=p, ecr=str(20 + (0 if p == "QB" else 200) + i)) for i, (p, n) in enumerate(men) if i >= drop] + [dict(page_type="dynasty-op", player=f"Veteran {i}", id=f"v{i}", pos="QB", ecr=str(i + 1)) for i in range(15)]
    rows += [dict(page_type="dynasty-rk", player="Kick Er", id="k", pos="K", ecr="1"), dict(page_type="dynasty-rk", player="No Rank", id="n", pos="WR", ecr="NA"), dict(page_type="redraft-op", player="Else Where", id="e", pos="WR", ecr="1")]
    o = io.StringIO(); w = csv.DictWriter(o, cols, extrasaction="ignore"); w.writeheader(); [w.writerow({**r, "fp_page": "x", "ecr_type": "x", "scrape_date": opday if opday and r["page_type"] == "dynasty-op" else day}) for r in rows[::-1]]; return o.getvalue()
OUT = f"{T}/data/draft-night.json"
def go(text, season="2027"):
    f = f"{T}/experts.csv"; open(f, "w", encoding="utf8").write(text) if text is not None else (os.path.exists(f) and os.remove(f))
    r = subprocess.run([sys.executable, SCRIPT, T, season, f], capture_output=True, text=True); return r, r.stdout + r.stderr
r, say = go(sheet("2026-12-25")); ok(r.returncode == 0 and not os.path.exists(OUT) and "more than 45 days" in say, "an order from Christmas: nothing written", say)
r, say = go(sheet("2027-04-30")); d = json.load(open(OUT)) if os.path.exists(OUT) else {}; qb = [[p, n] for p, n in cls if p == "QB"]; rest = [[p, n] for p, n in cls if p != "QB"]
ok(r.returncode == 0 and d.get("oneqb") == [[p, n] for p, n in cls] and d.get("sf") == qb + rest, "the day before the draft ends: both orders by hand (rookies only, by rank; no veteran, kicker or man without a rank)", say + str(d)[:300])
ok((d.get("season"), d.get("asof"), d.get("last"), d.get("until")) == (2027, "2027-04-30", "2027-05-01", "2027-05-04T23:59-05:00") and all(d.get(k) == FIT[k] for k in ("fit", "forms", "miss", "record")), "its dates (on from the draft's last day, three days at most) and the fitted numbers", str({k: d.get(k) for k in ("season", "asof", "last", "until")}))
b4 = open(OUT).read(); same = lambda: open(OUT).read() == b4 and not os.path.exists(OUT + ".tmp")
for name, text, words, season in [
    ("a file dated after the draft (it already knows the picks)", sheet("2027-05-07"), "after the draft ended", "2027"),
    ("last year's rookies still on the page", sheet("2027-04-30", [(p, "Last Years " + n) for p, n in cls]), "not this class yet", "2027"),
    ("a superflex page with no rookies on it", sheet("2027-04-30", drop=60), "no superflex order to use", "2027"),
    ("a superflex page with 17 of the first 36", sheet("2027-04-30", drop=19), "47%", "2027"),
    ("a superflex page dated after the draft beside an older rookie page", sheet("2027-04-30", opday="2027-05-08"), "after the draft ended", "2027"),
    ("no superflex list", sheet("2027-04-30", sf=False), "no rookie or superflex list", "2027"),
    ("no rookie list", sheet("2027-04-30", rk=False), "no rookie or superflex list", "2027"),
    ("the date column gone", sheet("2027-04-30", cols=F[:-1]), "::warning::draft night: KeyError", "2027"),
    ("a web page in place of the file", "<html>Too many requests</html>", "no rookie or superflex list", "2027"),
    ("an empty file", "", "no rookie or superflex list", "2027"),
    ("no file at all (a failed download)", None, "::warning::draft night: FileNotFoundError", "2027"),
    ("a class with no draft date", sheet("2027-04-30"), "no draft date for 2031", "2031")]:
    r, say = go(text, season); ok(r.returncode == 0 and same() and words in say, f"{name}: the one already written stays, and the job goes on", say)
half = [(p, n if i % 2 else "Last Years " + n) for i, (p, n) in enumerate(cls)]; r, say = go(sheet("2027-05-01", half)); d = json.load(open(OUT))
ok(d["asof"] == "2027-05-01" and "Jr." in str(d["oneqb"]), "a newer file from the draft's last day with 18 of its first 36 on the site's list: written over the older one", say)
less = [(p, n if i % 2 and i > 1 else "Last Years " + n) for i, (p, n) in enumerate(cls)]; b4 = open(OUT).read(); r, say = go(sheet("2027-05-01", less)); ok(same() and "47%" in say, "17 of 36: not written", say)
names = sum(1 for _ in FIT["fit"]); ok(names == 2 and all(set(v) == {"one", "pick", "ex", "QB", "RB", "TE", "qbpick"} and v["pick"] > 0 and v["ex"] > 0 for v in FIT["fit"].values()) and all(0 < v["w"] < 1 and v["slide"] >= 0 for v in FIT["forms"].values()), "the fitted numbers have the fields the page reads, a later pick and a lower rank both cost places", str(FIT)[:300])
shutil.rmtree(T); print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed"); sys.exit(0 if all(res) else 1)
