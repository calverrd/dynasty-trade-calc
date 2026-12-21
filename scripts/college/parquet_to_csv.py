"""Convert the parquet-only sportsdataverse college files to csv under data/college/.

Run by .github/workflows/college-csv.yml (this workspace has no parquet reader). Used by
scripts/backtests/prospects_2028/PLAN.md section 3a and jan_ideas_lab test 5.

    python3 scripts/college/parquet_to_csv.py <repo root>             # download and convert
    python3 scripts/college/parquet_to_csv.py <repo root> --selftest  # made-up files, no network

Each kind prints rows per season and its column list. A season that can't be fetched or read is reported with
ok: false and the run exits 1 after converting the rest, so a missing year never passes silently.
"""
import io
import json
import os
import sys
import urllib.request

import pandas as pd

SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
# Seasons: the first files on the release (checked Dec 21 2026; NUMBERS.md N157) through the current season.
KINDS = {
    "cfb_recruits": range(2008, 2027),
    "cfb_team_talent": range(2004, 2027),
}


def fetch(kind, y):
    url = f"{SDV}/{kind}/{kind}_{y}.parquet"
    return urllib.request.urlopen(url, timeout=180).read()


def convert(root, kind, years, get):
    out = os.path.join(root, "data", "college")
    os.makedirs(out, exist_ok=True)
    frames, report = [], []
    for y in years:
        try:
            d = pd.read_parquet(io.BytesIO(get(kind, y)))
            d["_file"] = y
            frames.append(d)
            report.append(dict(season=y, rows=len(d), ok=True))
        except Exception as e:
            report.append(dict(season=y, rows=0, ok=False, error=str(e)[:120]))
    cols = sorted(set().union(*[set(f.columns) for f in frames])) if frames else []
    if frames:
        pd.concat(frames, ignore_index=True).to_csv(os.path.join(out, f"{kind}.csv"), index=False)
    print(f"== {kind}: seasons {years.start}-{years.stop - 1}; columns {cols}")
    for r in report:
        print(json.dumps(r))
    return all(r["ok"] for r in report)


def selftest():
    import tempfile
    root = tempfile.mkdtemp()

    def fake(kind, y):
        if y == 2010:
            raise OSError("404 (injected)")
        b = io.BytesIO()
        pd.DataFrame({"season": [y, y], "player_name": ["a", "b"], "grade": [90.1, 80.2]}).to_parquet(b)
        return b.getvalue()

    ok = convert(root, "fake", range(2008, 2012), fake)
    d = pd.read_csv(os.path.join(root, "data", "college", "fake.csv"))
    assert not ok, "an injected missing season must fail the run"
    assert sorted(d._file.unique()) == [2008, 2009, 2011], d._file.unique()
    assert len(d) == 6 and set(d.columns) >= {"season", "player_name", "grade", "_file"}
    print("selftest ok: 3 seasons converted, the injected 2010 failure reported")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    root = sys.argv[1]
    results = [convert(root, k, ys, fetch) for k, ys in KINDS.items()]
    sys.exit(0 if all(results) else 1)
