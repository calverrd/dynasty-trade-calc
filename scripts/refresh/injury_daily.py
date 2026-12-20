#!/usr/bin/env python3
"""Daily injury-report archive (Dec 20 2026; the active-odds lab, after Fable's review). nflverse's injuries file keeps
only the latest report and practice status for each week, so the day-by-day practice log (Wednesday DNP, Thursday
limited, Friday full) is lost unless it's saved as it happens. Each run saves the current week's QB / RB / WR / TE rows
to data/archive/injury-daily/<season>/<US Eastern report date>.csv.gz, only when they differ from the last saved file.
Reports come out mid-afternoon ET, so a run before 15:00 ET belongs to the day before. Data only: nothing reads it yet.
Each write adds a row to _captures.csv in the same folder: file, UTC capture time, week, rows, SHA-256.
usage: injury_daily.py REPO [--file LOCAL_CSV]   (--file: tests, no download)"""
import datetime as dt, gzip, hashlib, io, os, sys, urllib.request
from zoneinfo import ZoneInfo
import pandas as pd
REPO = sys.argv[1]
REL = "https://github.com/nflverse/nflverse-data/releases/download/injuries/injuries_{}.csv"
POS = ["QB", "RB", "WR", "TE"]
COLS = ["season", "game_type", "team", "week", "gsis_id", "position", "full_name", "report_primary_injury", "report_secondary_injury",
        "report_status", "practice_primary_injury", "practice_secondary_injury", "practice_status"]
now = dt.datetime.now(dt.timezone.utc); et = now.astimezone(ZoneInfo("America/New_York"))
day = (et.date() - dt.timedelta(days=1 if et.hour < 15 else 0)).isoformat()   # the report date this run belongs to
season = now.year if now.month >= 8 else now.year - 1
if "--file" in sys.argv: raw = open(sys.argv[sys.argv.index("--file") + 1], "rb").read()
else:
    try: raw = urllib.request.urlopen(REL.format(season), timeout=60).read()
    except Exception as e: print(f"::warning::injuries_{season}.csv not available: {e}"); sys.exit(0)
df = pd.read_csv(io.BytesIO(raw), low_memory=False)
miss = [c for c in COLS if c not in df.columns]
if miss: print(f"::error::injuries file is missing columns {miss}"); sys.exit(1)
df = df[df.position.isin(POS)]
if not len(df): print("No QB / RB / WR / TE rows (offseason)."); sys.exit(0)
wk = int(df.week.max()); cur = df[df.week == wk][COLS].sort_values(["team", "gsis_id"]).reset_index(drop=True)
out_dir = os.path.join(REPO, "data", "archive", "injury-daily", str(season)); os.makedirs(out_dir, exist_ok=True)
body = cur.to_csv(index=False).encode()
prev = sorted(f for f in os.listdir(out_dir) if f.endswith(".csv.gz"))
if prev:
    with gzip.open(os.path.join(out_dir, prev[-1]), "rb") as f: old = f.read()
    if hashlib.sha256(old).hexdigest() == hashlib.sha256(body).hexdigest(): print(f"Unchanged since {prev[-1]}; nothing written."); sys.exit(0)
path = os.path.join(out_dir, f"{day}.csv.gz")
with gzip.GzipFile(path, "wb", mtime=0) as f: f.write(body)
# (Dec 20, Gemini) nflverse's file has no date_modified, so each write logs its own UTC capture time in a small index
# beside the snapshots (the snapshot itself stays content-only, so the unchanged check still compares like with like)
idx = os.path.join(out_dir, "_captures.csv"); new = not os.path.exists(idx)
with open(idx, "a") as f:
    if new: f.write("file,captured_utc,week,rows,sha256\n")
    f.write(f"{os.path.basename(path)},{now.strftime('%Y-%m-%dT%H:%M:%SZ')},{wk},{len(cur)},{hashlib.sha256(body).hexdigest()}\n")
print(f"Wrote {path}: week {wk}, {len(cur)} rows ({cur.practice_status.notna().sum()} with a practice status)")
