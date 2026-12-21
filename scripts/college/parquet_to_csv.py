"""Convert the parquet-only sportsdataverse college files to csv under data/college/.

Run by .github/workflows/college-csv.yml (this workspace has no parquet reader). Used by
scripts/backtests/prospects_2028/PLAN.md section 3a and jan_ideas_lab test 5.

    python3 scripts/college/parquet_to_csv.py <repo root>             # download and convert
    python3 scripts/college/parquet_to_csv.py <repo root> --selftest  # made-up files, no network

Writes data/college/<kind>.csv.gz. Each kind prints rows per season, its column list, the columns missing in each
season, and per-season non-empty counts for its key columns. A season that can't be fetched or read, or has zero
rows, is reported with ok: false and the run exits 1 after converting the rest, so a missing year never passes
silently and the workflow never commits a partial file. Ids stay whole numbers (convert_dtypes: a column with gaps
would otherwise be written as "333.0", Fable review 8b). Neither file has hometown columns (checked Dec 21); if one
ever appears it's dropped, since nothing uses it.
"""
import io
import json
import os
import sys
import urllib.request

import pandas as pd

SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
# Seasons: the first files on the release (checked Dec 21 2026; NUMBERS.md N157) through the current season.
KEY = {"cfb_recruits": ["recruit_id", "player_name", "team_id", "stars", "grade", "position"],
       "cfb_team_talent": ["team_id", "talent_composite", "talent_rank"]}
DROP = ("hometown", "city", "state_province", "latitude", "longitude", "country")   # not used; not republished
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
            d = d[[c for c in d.columns if not any(k in c.lower() for k in DROP)]]
            d["_file"] = y
            if not len(d):
                raise ValueError("zero rows")
            frames.append(d)
            report.append(dict(season=y, rows=len(d), ok=True))
        except Exception as e:
            report.append(dict(season=y, rows=0, ok=False, error=str(e)[:120]))
    cols = sorted(set().union(*[set(f.columns) for f in frames])) if frames else []
    print(f"== {kind}: seasons {years.start}-{years.stop - 1}; columns {cols}")
    for r, f in zip([r for r in report if r["ok"]], frames):
        miss = [c for c in cols if c not in f.columns]
        r["missing_cols"] = miss
        r["non_empty"] = {c: int(f[c].notna().sum()) if c in f.columns else 0 for c in KEY.get(kind, [])}
    for r in report:
        print(json.dumps(r))
    if frames:
        all_ = pd.concat(frames, ignore_index=True).convert_dtypes()
        all_.to_csv(os.path.join(out, f"{kind}.csv.gz"), index=False)
        old = os.path.join(out, f"{kind}.csv")
        if os.path.exists(old):
            os.remove(old)   # the first run wrote plain csv
    return all(r["ok"] for r in report)


def selftest():
    import tempfile
    root = tempfile.mkdtemp()

    def fake(kind, y):
        if y == 2010:
            raise OSError("404 (injected)")
        rows = [] if y == 2012 else [y, y]   # 2012: an empty season (injected)
        b = io.BytesIO()
        pd.DataFrame({"season": rows, "player_name": ["a", "b"][:len(rows)], "grade": [90.1, 80.2][:len(rows)],
                      "team_id": pd.array([333, None][:len(rows)], dtype="Int64"),
                      "hometown_city": ["x", "y"][:len(rows)]}).to_parquet(b)
        return b.getvalue()

    ok = convert(root, "fake", range(2008, 2013), fake)
    f = os.path.join(root, "data", "college", "fake.csv.gz")
    d = pd.read_csv(f, dtype=str)
    assert not ok, "an injected missing or empty season must fail the run"
    assert sorted(d._file.unique()) == ["2008", "2009", "2011"], d._file.unique()
    assert len(d) == 6 and set(d.columns) >= {"season", "player_name", "grade", "_file", "team_id"}
    assert "333" in set(d.team_id.dropna()) and not any("." in v for v in d.team_id.dropna()), d.team_id.tolist()
    assert not any("hometown" in c for c in d.columns), d.columns
    print("selftest ok: 3 seasons converted; the 404 and the empty season reported; ids whole; hometown dropped")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    root = sys.argv[1]
    results = [convert(root, k, ys, fetch) for k, ys in KINDS.items()]
    sys.exit(0 if all(results) else 1)
