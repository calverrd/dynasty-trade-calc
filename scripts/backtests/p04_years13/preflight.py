#!/usr/bin/env python3
"""P-04 pre-flight (swarm Pass #3, Dec 17): a read-only schema and coverage audit before the Years 1-3 relabel.

Reads, never writes: data/predraft_dataset.csv, data/stats/*.json, the nflverse combine file, and (optional) nflverse
weekly player files for a scoring-parity spot check. No model is fit and nothing in data/ or scripts/predraft/ changes.

usage: python3 -I scripts/backtests/p04_years13/preflight.py <repo root> --combine <combine.csv> [--nflv-week <dir>]
  --combine     nflverse combine.csv (releases/download/combine/combine.csv)
  --nflv-week   a folder holding stats_player_week_<year>.csv files; every year found there is parity-checked

Every count is stamped with its population, target and snapshot (CLAUDE.md rule 2).
"""
import json, os, sys, glob, math, datetime
import pandas as pd

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ".")
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
COMBINE, NFLV_WEEK = arg("--combine"), arg("--nflv-week")
sys.path.insert(0, os.path.join(ROOT, "scripts", "report"))
from build_report import ppr, load_stats   # the repo's own full-PPR scorer and stats loader (rule 3)

T = datetime.date.today()
LCS = T.year - 1 if T.month >= 3 else T.year - 2          # qb_model.py's last-completed-season rule (L213)
MARKS = {"WR": (12, 14), "RB": (12, 15), "TE": (12, 17)}   # safe / up, build.py UP (NUMBERS N47)
CLS = (2011, 2024)                                          # the classes P-04's PLAN names (2011 = first full college data)
print(f"# P-04 pre-flight · run {T.isoformat()} · lcs {LCS} (qb_model rule) · classes {CLS[0]}-{CLS[1]}")
print(f"  repo snapshot: {os.popen(f'git -C {ROOT} log -1 --format=%h_%cs').read().strip()}")

ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
D = ds[(ds.yr >= CLS[0]) & (ds.yr <= CLS[1]) & ds.pos.isin(["WR", "RB", "TE"])].copy()
drafted = D.pick.notna()
print(f"\n## 0. Dataset rows (population: predraft_dataset.csv, WR/RB/TE, classes {CLS[0]}-{CLS[1]})")
print(D.assign(drafted=drafted).groupby(["pos", "drafted"]).size().unstack(fill_value=0).rename(columns={True: "drafted", False: "undrafted"}).rename_axis(columns=None).to_string())

# ------------------------------------------------------------------ 1. combine (TE)
print(f"\n## 1. Combine coverage for TEs (population: drafted TEs in the dataset, classes {CLS[0]}-{CLS[1]})")
te = D[(D.pos == "TE") & drafted].copy()
print(f"  drafted TEs: {len(te)} across {te.yr.nunique()} classes")
print("  dataset's own fields, share missing: " + ", ".join(f"{c} {te[c].isna().mean():.1%}" for c in ["ht", "wt", "forty", "hass", "speed_score"]))
print(f"  dataset combine flag: {int((te["combine"] == 1).sum())} at the Combine, {int((te["combine"] != 1).sum())} not; "
      f"no_forty = 1: {int((te.no_forty == 1).sum())} (of them at the Combine but no forty: {int(((te.no_forty == 1) & (te["combine"] == 1)).sum())})")
if COMBINE:
    c = pd.read_csv(COMBINE)
    print(f"  combine file: {COMBINE} · {len(c)} rows · seasons {int(c.season.min())}-{int(c.season.max())} · columns: {', '.join(c.columns)}")
    print(f"  10-yard split: {'present' if any('ten' in x or '10' in x for x in c.columns) else 'NOT in the nflverse combine file (no ten_yd column)'}; RAS: not in it either (a third-party composite)")
    m = te.merge(c, left_on="pfr", right_on="pfr_id", how="left", suffixes=("", "_c"), indicator=True)
    hit = m._merge == "both"
    print(f"  joined by pfr id: {int(hit.sum())} of {len(te)} drafted TEs have a combine-file row ({int((~hit).sum())} none; no pfr id: {int(te.pfr.isna().sum())})")
    J = m[hit]
    print("  combine-file fields, share missing among joined TEs: " + ", ".join(f"{f} {J[f].isna().mean():.1%}" for f in ["ht_c", "wt_c", "forty_c", "vertical", "broad_jump", "cone", "shuttle", "bench"] if f in J))
    allte = c[(c.pos == "TE") & (c.season >= CLS[0]) & (c.season <= CLS[1])]
    print(f"  every TE row in the combine file {CLS[0]}-{CLS[1]} (drafted or not): {len(allte)}; missing: " + ", ".join(f"{f} {allte[f].isna().mean():.1%}" for f in ["forty", "vertical", "broad_jump", "cone", "shuttle"]))
    # the dataset's forty vs the combine file's (same player): disagreements mean a pro-day time or a second source
    both = J[J.forty.notna() & J.forty_c.notna()]
    print(f"  dataset forty vs combine-file forty, both present: {len(both)}; differ by > 0.005 s: {int((abs(both.forty - both.forty_c) > 0.005).sum())}")
    nf_but_ran = J[(J.no_forty == 1) & J.forty_c.notna()]
    print(f"  no_forty = 1 in the dataset but a combine-file forty: {len(nf_but_ran)}" + (": " + ", ".join(f"{r['name']} {int(r.yr)}" for _, r in nf_but_ran.head(10).iterrows()) if len(nf_but_ran) else ""))
    print("  spot checks (2025 class, outside the window; dataset row, then combine-file row):")
    for nm in ["Harold Fannin", "Colston Loveland"]:
        r = ds[ds.name.str.contains(nm, case=False, na=False)]
        for _, x in r.iterrows():
            print(f"    dataset: {x['name']} {int(x.yr)} pick {x.pick} ht {x.ht} wt {x.wt} forty {x.forty} combine {x["combine"]} no_forty {x.no_forty} hass {x.hass}")
            cr = c[(c.pfr_id == x.pfr)] if isinstance(x.pfr, str) else c[c.player_name.str.contains(nm, case=False, na=False)]
            for _, y in cr.iterrows():
                print(f"    combine: {y.player_name} {int(y.season)} ht {y.ht} wt {y.wt} forty {y.forty} vertical {y.vertical} broad {y.broad_jump} cone {y.cone} shuttle {y.shuttle}")
            if not len(cr): print("    combine: no row")

# ------------------------------------------------------------------ 2. stats files
print("\n## 2. data/stats schema (population: every year file on disk)")
ix = json.load(open(os.path.join(ROOT, "data", "stats", "index.json")))
pl = json.load(open(os.path.join(ROOT, "data", "stats", "players.json")))
years = sorted(int(os.path.basename(f)[:4]) for f in glob.glob(os.path.join(ROOT, "data", "stats", "[12][0-9][0-9][0-9].json")))
print(f"  year files {years[0]}-{years[-1]} ({len(years)}); index.json seasons {len(ix['seasons'])}; players.json keys {list(pl)} (g: gsis id -> [first, last season])")
bad_cols, over, dup, notin, span = [], 0, 0, 0, 0
STATS = {}
for y in years:
    f = json.load(open(os.path.join(ROOT, "data", "stats", f"{y}.json")))
    if f["cols"] != ix["cols"]: bad_cols.append(y)
    W = f["weeks"]
    for pid, p in f["players"].items():
        ws = [r[0] for r in p["rows"]]
        over += sum(1 for w in ws if w > W)
        dup += len(ws) - len(set(ws))
        g = pl["g"].get(pid)
        if g is None: notin += 1
        elif not (g[0] <= y <= g[1]): span += 1
    STATS[y] = load_stats(ROOT, y)[1]   # (file, {gsis id: {n, pos, sl, rows (dicts, each with fp = ppr)}})
meta = {s["season"]: s for s in ix["seasons"]}
print(f"  cols differ from index.json in: {bad_cols or 'none'}")
print(f"  regular season only: rows past the file's own week count (17 through 2020, 18 from 2021): {over}; a week twice for one player: {dup}")
print(f"  player ids not in players.json: {notin}; a season outside his players.json span: {span}")
print("  final flags: " + ", ".join(f"{y}{'' if meta[y]['final'] else ' (not final, ' + str(meta[y]['weeks']) + ' weeks)'}" for y in years if not meta[y]["final"]) or "all final")

if NFLV_WEEK:
    print("\n  scoring parity, data/stats ppr() vs nflverse fantasy_points_ppr (population: REG player-weeks in both, QB/RB/WR/TE):")
    for fn in sorted(glob.glob(os.path.join(NFLV_WEEK, "stats_player_week_*.csv"))):
        y = int(fn[-8:-4])
        if y not in STATS: continue
        w = pd.read_csv(fn, usecols=["player_id", "position", "week", "season_type", "fantasy_points_ppr"], low_memory=False)
        w = w[(w.season_type == "REG") & w.position.isin(["QB", "RB", "WR", "TE"])]
        ours = {(pid, r["w"]): ppr(r) for pid, p in STATS[y].items() for r in p["rows"]}
        k = [(a, b, c) for a, b, c in zip(w.player_id, w.week, w.fantasy_points_ppr) if (a, b) in ours]
        diff = [abs(ours[(a, b)] - c) for a, b, c in k]
        print(f"    {y}: {len(w)} nflverse rows, {len(k)} matched ({len(w) - len(k)} only in nflverse); |diff| > 0.05 on {sum(d > 0.05 for d in diff)}, max {max(diff):.2f}")
        big = sorted(((abs(ours[(a, b)] - c), a, b, round(ours[(a, b)], 2), c) for a, b, c in k if abs(ours[(a, b)] - c) > 0.05), reverse=True)
        from collections import Counter
        print(f"      differences by size: {dict(Counter(round(d[0], 1) for d in big).most_common(6))}")
        ww = pd.read_csv(fn, low_memory=False); ww = ww[ww.season_type == "REG"]
        only = ww[ww.position.isin(["QB", "RB", "WR", "TE"]) & ~ww.apply(lambda r: (r.player_id, r.week) in ours, axis=1)]
        print(f"      only in nflverse: fantasy_points_ppr all zero on {int((only.fantasy_points_ppr.fillna(0) == 0).sum())} of {len(only)}; "
              f"nonzero max {only.fantasy_points_ppr.max():.1f}; those ids in this year's stats file under another week: {int(only.player_id.isin(set(STATS[y])).sum())}")

# ------------------------------------------------------------------ 3. Years 1-3 windows
print(f"\n## 3. Years 1-3 windows (target: best 8+-game REG season PPG in seasons yr..yr+2, full PPR, TE +0.5 a catch as build.py)")
print(f"  a class is settled for Years 1-3 when yr + 2 <= lcs ({LCS}): classes {CLS[0]}-{LCS - 2} now. The 2024 class's Year 3 is the 2026 season;"
      f" by the lcs rule it settles when lcs reaches 2026, in March {T.year + (1 if T.month >= 3 else 0)}, not after Week 18, unless the plan overrides lcs (PLAN step 2).")
def season_ppg(pid, y, pos):
    p = (STATS.get(y) or {}).get(pid)
    if not p: return None, 0
    g = len(p["rows"]); pts = sum(ppr(r) + (0.5 * r["rec"] if pos == "TE" else 0) for r in p["rows"])
    return (pts / g if g >= 8 else None), g
rows = []
for _, r in D[drafted].iterrows():
    if not isinstance(r.gsis, str): rows.append(dict(pos=r.pos, yr=int(r.yr), gsis=None, seen=False, y13=None, any_=None, src=r.outcome_src, safe=r.safe, up=r.up)); continue
    y13 = [season_ppg(r.gsis, y, r.pos) for y in range(int(r.yr), int(r.yr) + 3)]
    anyp = [season_ppg(r.gsis, y, r.pos) for y in years if y >= r.yr]
    seen = any(g > 0 for _, g in anyp)
    b13 = max([v for v, _ in y13 if v is not None], default=0.0); ba = max([v for v, _ in anyp if v is not None], default=0.0)
    rows.append(dict(pos=r.pos, yr=int(r.yr), gsis=r.gsis, seen=seen, y13=b13, any_=ba, src=r.outcome_src, safe=r.safe, up=r.up))
R = pd.DataFrame(rows)
print(f"  drafted rows {len(R)}; no gsis id: {int(R.gsis.isna().sum())}; a gsis id with no row in any stats file: {int((R.gsis.notna() & ~R.seen).sum())}")
ng = D[drafted & D.gsis.isna()]
print(f"    no gsis id (build.py labels them 0 without a lookup): " + "; ".join(f"{r['name']} {r.pos} {int(r.yr)} #{int(r.pick)} (src {r.outcome_src})" for _, r in ng.iterrows()))
ns = D[drafted].merge(R[R.gsis.notna() & ~R.seen][["gsis"]], on="gsis")
print(f"    those {len(ns)} by draft round: {ns.rd.value_counts().sort_index().to_dict()}; by class: {ns.yr.value_counts().sort_index().to_dict()}")
print(f"    in classes {CLS[0]}-{LCS - 2}: {int((ns.yr <= LCS - 2).sum())}; earliest picks: " + "; ".join(f"{r['name']} {r.pos} {int(r.yr)} #{int(r.pick)}" for _, r in ns.sort_values("pick").head(6).iterrows()))
for pos in ["WR", "RB", "TE"]:
    x = R[(R.pos == pos) & (R.yr <= LCS - 2) & R.gsis.notna()]
    lo, hi = MARKS[pos]
    print(f"  {pos} · drafted, classes {CLS[0]}-{LCS - 2} ({x.yr.nunique()} classes, {len(x)} players):")
    for nm, mk, col in [("safe", lo, "safe"), ("up", hi, "up")]:
        lab13 = (x.y13 >= mk - 1e-9).astype(int); laba = (x.any_ >= mk - 1e-9).astype(int); ship = x[col]
        n = x[col].notna()
        print(f"    {nm} {mk}+: Years 1-3 {int(lab13.sum())} · any season (stats files) {int(laba.sum())} · shipped label {int(ship.sum())} "
              f"(sheet {int(x[x.src == 'sheet'][col].sum())}, nflverse {int(x[x.src == 'nflverse'][col].sum())}) · "
              f"shipped 1 but Years 1-3 0: {int(((ship == 1) & (lab13 == 0) & n).sum())} · shipped 0 but Years 1-3 1: {int(((ship == 0) & (lab13 == 1) & n).sum())} · "
              f"stats-file any-season vs shipped nflverse-sourced, disagree: {int(((laba != ship) & (x.src == 'nflverse') & n).sum())}")
print("\n## 4. Coverage between the dataset and the combine file's drafted players (population: draft_ovr present, WR/RB/TE, "
      f"draft years {CLS[0]}-{CLS[1]})")
if COMBINE:
    cd = c[c.draft_ovr.notna() & c.pos.isin(["WR", "RB", "TE"]) & (c.draft_year >= CLS[0]) & (c.draft_year <= CLS[1])]
    inds = set(D.pfr.dropna())
    miss = cd[~cd.pfr_id.isin(inds)]
    print(f"  drafted in the combine file: {len(cd)}; not in the dataset by pfr id: {len(miss)}" + (" (" + ", ".join(f"{p} {n}" for p, n in miss.pos.value_counts().items()) + ")" if len(miss) else ""))
    if len(miss): print("    e.g. " + "; ".join(f"{r.player_name} {r.pos} {int(r.draft_year)} #{int(r.draft_ovr)}" for r in miss.sort_values("draft_ovr").head(12).itertuples()))
    dpf = D[drafted & D.pfr.notna()]
    print(f"  drafted in the dataset with a pfr id: {len(dpf)}; not in the combine file: {int((~dpf.pfr.isin(set(c.pfr_id.dropna()))).sum())} (the combine file lists invitees and drafted players)")
print("\nNotes: data/stats leaves out a player's 0-point weeks (all 'only in nflverse' rows above score 0), so games played and the"
      " 8-game bar differ from nflverse's; its fl is nflverse's fumbles_lost_total (return plays too), where nflverse's own"
      " fantasy_points_ppr counts scrimmage fumbles only: the 2.0 differences. Section 3's counts use data/stats; P-04's labels"
      " come from nflverse (PLAN step 1).\n(read-only: nothing written)")
