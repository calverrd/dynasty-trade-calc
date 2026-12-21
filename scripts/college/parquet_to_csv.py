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
# location columns, matched as whole underscore-separated name parts (a column that merely contains "city" isn't
# dropped); not used, not republished. The names dropped are printed.
DROP = {"hometown", "city", "state", "province", "latitude", "longitude", "country", "lat", "lon", "lng", "zip"}
# a season fails if every row is empty in one of these (the 2028 lab ranks recruits by grade; Fable review 8c)
NEED = {"cfb_recruits": ["grade", "recruit_id", "player_name"], "cfb_team_talent": ["talent_composite", "team_id"]}


def dropped(cols):
    return [c for c in cols if set(c.lower().split("_")) & DROP]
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
            gone = dropped(d.columns)
            if gone:
                print(f"{kind} {y}: dropped {gone}")
            d = d.drop(columns=gone)
            d["_file"] = y
            if not len(d):
                raise ValueError("zero rows")
            empty = [c for c in NEED.get(kind, []) if c not in d.columns or d[c].notna().sum() == 0]
            if empty:
                raise ValueError(f"all empty: {empty}")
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
        # mtime 0: the gzip header carries no timestamp, so a rerun with the same data writes the same bytes and the
        # workflow commits nothing (Dec 21: the second run made a byte-only commit, fa20100)
        all_.to_csv(os.path.join(out, f"{kind}.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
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
        cols = {"season": rows, "player_name": ["a", "b"][:len(rows)],
                "grade": ([None, None] if y == 2013 else [90.1, 80.2])[:len(rows)],   # 2013: grade all empty (injected)
                # a decimal column with a gap, as the real team_id: written "333.0" without convert_dtypes
                "team_id": [333.0, None][:len(rows)],
                "hometown_city": ["x", "y"][:len(rows)], "velocity": [1.0, 2.0][:len(rows)]}   # velocity: not a location
        b = io.BytesIO()
        pd.DataFrame(cols).to_parquet(b)
        return b.getvalue()

    NEED["fake"] = ["grade"]
    ok = convert(root, "fake", range(2008, 2014), fake)
    f = os.path.join(root, "data", "college", "fake.csv.gz")
    d = pd.read_csv(f, dtype=str)
    assert not ok, "an injected missing, empty or all-empty-grade season must fail the run"
    assert sorted(d._file.unique()) == ["2008", "2009", "2011"], d._file.unique()
    assert len(d) == 6 and set(d.columns) >= {"season", "player_name", "grade", "_file", "team_id", "velocity"}, d.columns
    assert "333" in set(d.team_id.dropna()) and not any("." in v for v in d.team_id.dropna()), d.team_id.tolist()
    assert not any("hometown" in c for c in d.columns), d.columns
    # the fix is what makes the id whole: without convert_dtypes the same column is written with a decimal
    raw = pd.DataFrame({"team_id": [333.0, None]}).to_csv(index=False)
    assert "333.0" in raw, raw
    assert dropped(["hometown_city", "velocity", "ethnicity", "state"]) == ["hometown_city", "state"]
    print("selftest ok: 3 seasons converted; the 404, the empty season and the all-empty grade reported; "
          "a decimal id with a gap written whole; location columns dropped by name part")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    root = sys.argv[1]
    results = [convert(root, k, ys, fetch) for k, ys in KINDS.items()]
    sys.exit(0 if all(results) else 1)
