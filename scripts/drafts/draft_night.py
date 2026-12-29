#!/usr/bin/env python3
"""What the Draft Board needs on the evening the NFL draft ends, before any real rookie draft is in -> data/draft-night.json (J71, scripts/backtests/draft_night).

The experts' rookie order from the last weekly file dated on or before the draft's last day (FantasyPros, through DynastyProcess), superflex and one QB, with the fitted numbers of
draft_night_fit.json beside it. The page turns a man's NFL pick, his place in that order and his position into a price, and drops all of this once three real drafts of the format are in
(data/rookie-adp.json) or the days are over. Standard library only.

usage: draft_night.py <repo root> <season> [the experts' csv, instead of the download]
Nothing is written, and the exit code is 0, when: the file is dated after the draft's last day (the one already written stays), it's older than OLDEST days, its rookies aren't this class yet, or its superflex page doesn't have them.
"""
import csv, io, json, os, sys, urllib.request
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rookie_adp import DRAFT_END  # noqa: E402  (one table of the drafts' last days, NUMBERS.md N215)

URL = "https://raw.githubusercontent.com/dynastyprocess/data/master/files/db_fpecr_latest.csv"
POS = ("QB", "RB", "WR", "TE")
OLDEST = 45      # NUMBERS.md N269: days before the draft's end an order may be from; the lab's were all a day old, and the page says how old this one is
SAME = 0.5       # N269: this share of its first 36 names has to be on the site's list of the class (the experts' rookie page shows last year's class until winter), and on their superflex page
norm = lambda s: "".join(c for c in str(s).lower().replace(" jr", "").replace(" sr", "").replace(" iii", "").replace(" ii", "") if c.isalpha())


def build(root, season, text):
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r.get("page_type") in ("dynasty-rk", "dynasty-op") and r.get("pos") in POS and r.get("ecr") not in (None, "", "NA")]
    rk = sorted((r for r in rows if r["page_type"] == "dynasty-rk"), key=lambda r: float(r["ecr"])); op = sorted((r for r in rows if r["page_type"] == "dynasty-op"), key=lambda r: float(r["ecr"]))
    if not rk or not op: return None, "the experts' file has no rookie or superflex list"
    end, day = date.fromisoformat(DRAFT_END[season]), max(date.fromisoformat(r["scrape_date"]) for r in rk + op)      # the later of the two pages: neither may know the picks
    if day > end: return None, f"the experts' file is from {day}, after the draft ended ({end}); the one written before it stays"
    if (end - day).days > OLDEST: return None, f"the experts' file is from {day}, more than {OLDEST} days before the draft ends ({end})"
    beta = json.load(open(os.path.join(root, "data", "prospects-beta.json"))); cls = {(p, norm(a[v["fields"].index("n")])) for p, v in beta["pos"].items() for a in v["rows"] if a[v["fields"].index("yr")] == season}
    top = rk[:36]; same = sum((r["pos"], norm(r["player"])) in cls for r in top) / len(top)
    if same < SAME: return None, f"only {same:.0%} of the experts' first {len(top)} rookies are on the site's {season} list: not this class yet"
    ids = {r["id"] for r in rk}; on = sum(r["id"] in {q["id"] for q in op} for r in top) / len(top)
    if on < SAME: return None, f"only {on:.0%} of the experts' first {len(top)} rookies are on their superflex page: no superflex order to use"
    names = lambda q: [[r["pos"], r["player"]] for r in q]; fit = json.load(open(os.path.join(root, "scripts", "drafts", "draft_night_fit.json")))
    return dict(season=season, asof=str(day), last=str(end), until=f"{end + timedelta(days=fit['days'])}T23:59-05:00", sf=names(r for r in op if r["id"] in ids), oneqb=names(rk), **{k: fit[k] for k in ("fit", "forms", "miss", "record")}), f"{season}: the experts' order of {day}, {len(rk)} rookies"


def main(a):
    if len(a) < 2: sys.exit(__doc__)
    root, season = a[0], int(a[1])
    if season not in DRAFT_END: print(f"no draft date for {season}"); return
    try:
        text = open(a[2], encoding="utf8").read() if len(a) > 2 else urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode("utf8")
        d, why = build(root, season, text)
    except Exception as e:      # a failed download or a changed file never stops the job after it
        print(f"::warning::draft night: {type(e).__name__}: {e}; data/draft-night.json is left as it was"); return
    print(why)
    if d:
        out = os.path.join(root, "data", "draft-night.json"); json.dump(d, open(out + ".tmp", "w"), separators=(",", ":"), ensure_ascii=False); os.replace(out + ".tmp", out)


if __name__ == "__main__":
    main(sys.argv[1:])
