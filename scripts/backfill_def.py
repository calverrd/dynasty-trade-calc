#!/usr/bin/env python3
"""Add the D/ST "def" block to data/stats season files that don't have one (Dec 18 2026).

Why: build_stats.py added the "def" block (team-defense stats, counted from nflverse play-by-play) after the 2016-2025
files were already final, and it never rewrites a final season without --rebuild (which would also rebuild every
player row). 1999-2015 were built later, so they have it. This script runs build_stats.py's own build_def() (loaded
from its source, not copied) and writes only the "def" key, leaving every other key of the file as it was.

  --check SEASON [SEASON ...]   rebuild those seasons' def blocks and compare them with the files' own, row for row,
                                on the weeks and columns the file has (exit 1 on any difference); writes nothing
  --redo SEASON [SEASON ...]    (Dec 22) the same check, then write the new block: for a column build_def() has gained
                                (stop4, fourth-down stops), so the season's file has it before its next refresh. Nothing is
                                written if any number the file already has comes out different
  SEASON [SEASON ...]           backfill: only seasons whose file has no def block; refuses to overwrite one
usage: python3 scripts/backfill_def.py RAW_DIR STATS_DIR (--check SEASONS | --redo SEASONS | SEASONS)
"""
import ast, json, os, sys, urllib.request
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "build_stats.py")


def load_build_def():
    """build_def and what it uses (num, TEAM, ST_PLAYS, DEF_COLS), executed from build_stats.py's source."""
    tree = ast.parse(open(SRC).read())
    keep = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name in ("build_def", "num"):
            keep.append(n)
        elif isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("TEAM", "ST_PLAYS", "DEF_COLS") for t in n.targets):
            keep.append(n)
    ns = {"pd": pd, "math": __import__("math")}
    exec(compile(ast.Module(body=keep, type_ignores=[]), SRC, "exec"), ns)
    missing = {"build_def", "num", "TEAM", "ST_PLAYS", "DEF_COLS"} - set(ns)
    if missing:
        sys.exit(f"build_stats.py no longer defines {sorted(missing)}")
    return ns


REL = "https://github.com/nflverse/nflverse-data/releases/download"


def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return path
    tmp = path + ".part"
    with urllib.request.urlopen(url, timeout=600) as r, open(tmp, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    os.replace(tmp, path)
    return path


def build(ns, raw, y):
    pbp = fetch(f"{REL}/pbp/play_by_play_{y}.csv.gz", os.path.join(raw, f"play_by_play_{y}.csv.gz"))
    team = os.path.join(raw, f"stats_team_week_{y}.csv")
    try:
        fetch(f"{REL}/stats_team/stats_team_week_{y}.csv", team)
    except Exception as e:  # noqa: BLE001  (build_stats treats it as optional too)
        print(f"  {y}: stats_team not available ({e}); yards from play-by-play")
        team = None
    return ns["build_def"](pbp, team)


def write(path, doc, block):
    """the season's file with its def block set to this one, every other key as it was"""
    doc["def"] = block
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"), allow_nan=False)
    os.replace(tmp, path)


def main():
    raw, stats = sys.argv[1], sys.argv[2]
    args = sys.argv[3:]
    redo = bool(args) and args[0] == "--redo"
    check = redo or (bool(args) and args[0] == "--check")
    seasons = [int(a) for a in (args[1:] if check else args)]
    ns = load_build_def()
    bad = 0
    for y in seasons:
        path = os.path.join(stats, f"{y}.json")
        doc = json.load(open(path))
        old = doc.get("def")
        if check:
            if not (isinstance(old, dict) and old.get("rows")):
                print(f"{y}: no def block to check against"); bad += 1; continue
            new = build(ns, raw, y)
            weeks, n = {r[0] for r in old["rows"]}, len(old["cols"])
            a = sorted(tuple(r) for r in old["rows"]); b = sorted(tuple(r[:n]) for r in new["rows"] if r[0] in weeks)
            diff = [(x, z) for x, z in zip(a, b) if x != z]
            ok = len(a) == len(b) and not diff and old["cols"] == new["cols"][:n]
            print(f"{y}: {'PARITY' if ok else 'DIFFERENT'}: file {len(a)} team-games, rebuilt {len(b)} on the same weeks "
                  f"({min(weeks)}-{max(weeks)}); {len(diff)} rows differ" + (f"; first: file {diff[0][0]} vs rebuilt {diff[0][1]}" if diff else "")
                  + (f"; new columns {new['cols'][n:]}" if new["cols"][n:] else ""))
            bad += 0 if ok else 1
            if redo and ok:
                write(path, doc, {"cols": new["cols"], "rows": [r for r in new["rows"] if r[0] in weeks]})
                print(f"{y}: written")
            continue
        if isinstance(old, dict) and old.get("rows"):
            print(f"{y}: already has a def block ({len(old['rows'])} rows); left as it is"); continue
        new = build(ns, raw, y)
        if not new:
            print(f"{y}: play-by-play gave no rows; nothing written"); bad += 1; continue
        write(path, doc, new)
        print(f"{y}: wrote def block, {len(new['rows'])} team-games, weeks {min(r[0] for r in new['rows'])}-{max(r[0] for r in new['rows'])}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
