#!/usr/bin/env python3
"""J1 (staged Dec 18 2026): the sell table (data/age-curves.json sell.table) built by a script for the first time.

Cells: odds a current starter (12+ PPG, 8+ games) posts 12+ PPG (8+ games) again next season, by position (RB / WR
PPR, TE + 0.5 a catch), age band (age on Sep 1; band edges `ages`) and side (PPG at or above the position's median
`med`, else below). A cell is [hits, players]. Base seasons first..last.
What the script derives and what it keeps (checked Dec 18 on base seasons 2015-2024 against the shipped table):
  med     the median PPG of the base rows, to one decimal: reproduces all three positions (RB 14.9, WR 15.0, TE 14.4)
  ages    the band edges: kept as shipped (hand-set; NUMBERS N146)
  pooling which adjacent age bands share a cell: kept as shipped (`--pooling shipped`, the default). Pooling to keep
          odds from rising with age alone (`--pooling monotone`) reproduces WR (both sides) and TE (top) but not RB
          (both sides) or TE (below the median), which were also pooled where bands were small; that rule isn't
          recorded (NUMBERS N146, rework). With the shipped pooling, any group that ends up with higher odds than the
          younger group beside it is pooled with it (the table's "odds never rise with age" rule), and the run says so.
Parity (rule 4): `--parity` recounts 2015-2024 with the shipped layout and must match every cell exactly (exit 1 if not).
January (J1): base seasons 2011-2025 (outcome 2026; the 2011 floor, CLAUDE.md rule 5, owner Dec 28 2026; J12 had 2000), the SELL rules
unchanged, the cells recounted; `--write`
only after the owner's go. The age-curve table (ageCurves) stays as it is: its recipe isn't recorded and a recount
here doesn't reproduce it (NOTES J1, Dec 18), so it needs its recipe pinned first.
usage: python3 -I scripts/age/build_sell_table.py RAW_DIR [--parity] [--first 2011] [--last N] [--pooling shipped|monotone] [--write]
       RAW_DIR: nflverse stats_<year>.csv (weekly player stats), players.csv, games.csv
"""
from __future__ import annotations

import argparse, json, os, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nextyear_lib as NL  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
MARK = 12.0          # the sell table's repeat mark (NUMBERS N146)
POS = ("RB", "WR", "TE")
PARITY = (2015, 2024)   # the shipped table's window ("nflverse 2015-2024")


def base(ss, pos, first, last):
    if pos != "TE":                       # RB / WR: plain PPR (season_table's ppg is already PPR for them)
        ss = ss.assign(ppg=ss.pts / ss.gp)
    return NL.base_rows(ss, MARK, first, last)


def raw_cells(B, med, ages):
    band = np.array([sum(a >= x for x in ages) for a in B.age])
    out = {}
    for side, m in (("top", (B.ppg >= med).values), ("bot", (B.ppg < med).values)):
        out[side] = [[int(B.y.values[m & (band == i)].sum()), int((m & (band == i)).sum())] for i in range(len(ages) + 1)]
    return out


def groups_of(cells):
    """The shipped layout's pooling: consecutive bands with identical [hits, players] are one cell."""
    g = [[0]]
    for i in range(1, len(cells)):
        (g[-1].append(i) if cells[i] == cells[i - 1] else g.append([i]))
    return g


def pool(cells, groups):
    out = []
    for g in groups:
        k, n = sum(cells[i][0] for i in g), sum(cells[i][1] for i in g)
        out += [[k, n]] * len(g)
    return out


def monotone(cells, groups):
    """Pool adjacent groups until no group's odds are above the younger group's. Returns (groups, pooled count)."""
    g = [list(x) for x in groups]; merged = 0
    rate = lambda b: (sum(cells[i][0] for i in b) / sum(cells[i][1] for i in b)) if sum(cells[i][1] for i in b) else 0.0
    j = 0
    while j < len(g) - 1:
        if rate(g[j + 1]) > rate(g[j]) + 1e-12:
            g[j] += g.pop(j + 1); merged += 1; j = max(j - 1, 0)
        else:
            j += 1
    return g, merged


def build(B, shipped, pooling="shipped"):
    """One position's table {med, ages, top, bot} and notes."""
    med = round(float(B.ppg.median()), 1); ages = list(shipped["ages"])
    raw = raw_cells(B, med, ages); out = {"med": med, "ages": ages}; notes = []
    for side in ("top", "bot"):
        start = groups_of(shipped[side]) if pooling == "shipped" else [[i] for i in range(len(ages) + 1)]
        g, merged = monotone(raw[side], start)
        if merged and pooling == "shipped":
            notes.append(f"{side}: {merged} pooling(s) added so odds don't rise with age")
        out[side] = pool(raw[side], g)
    return out, notes, raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("--parity", action="store_true")
    ap.add_argument("--first", type=int, default=2011); ap.add_argument("--last", type=int, default=None)      # 2011: the floor (rule 5, NUMBERS N233; was 2000)
    ap.add_argument("--pooling", default="shipped", choices=["shipped", "monotone"])
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    path = os.path.join(ROOT, "data", "age-curves.json"); doc = json.load(open(path)); ship = doc["sell"]["table"]
    games = pd.read_csv(os.path.join(a.raw, "games.csv"), low_memory=False)
    first, last = PARITY if a.parity else (a.first, a.last if a.last is not None else NL.last_complete(games) - 1)
    weeks = pd.concat([pd.read_csv(os.path.join(a.raw, f"stats_{y}.csv"), low_memory=False, usecols=lambda c: c in NL.WEEK_COLS)
                       for y in range(first, last + 2)])
    pl = pd.read_csv(os.path.join(a.raw, "players.csv"), low_memory=False)
    print(f"# Sell table, base seasons {first}-{last}, pooling {a.pooling}{' (parity check against the shipped table)' if a.parity else ''}")
    new, bad = {}, 0
    for pos in POS:
        B = base(NL.season_table(weeks, pl, pos), pos, first, last)
        t, notes, raw = build(B, ship[pos], a.pooling); new[pos] = t
        print(f"{pos}: {len(B)} base seasons, {int(B.y.sum())} repeated; med {t['med']} (shipped {ship[pos]['med']})" + (f"; {'; '.join(notes)}" if notes else ""))
        for side in ("top", "bot"):
            same = t[side] == ship[pos][side]
            bad += int(a.parity and not same)
            print(f"  {side}: {t[side]}{'' if same else f'   shipped {ship[pos][side]}'}")
            print(f"       raw bands {raw[side]}")
        bad += int(a.parity and t["med"] != ship[pos]["med"])
    if a.parity:
        print("PARITY", "PASSED" if not bad else f"FAILED ({bad} differences)"); sys.exit(1 if bad else 0)
    if a.write:
        if last < 2025:
            sys.exit("--write is for January's build (base seasons through 2025, outcome 2026)")
        doc["sell"]["table"] = new
        doc["sell"]["about"] = (doc["sell"]["about"].split(" nflverse ")[0] + f" nflverse {first}-{last} (scripts/age/build_sell_table.py).")
        open(path, "w").write(json.dumps(doc, indent=1, ensure_ascii=False) + "\n"); print("wrote", path)


if __name__ == "__main__":
    main()
