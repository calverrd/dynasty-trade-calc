#!/usr/bin/env python3
"""Kicker accuracy backtest (shadow, Dec 18 2026; owner's request). Offline: reads data/stats, data/archive,
data/projlog and nflverse games.csv; writes only OUT_DIR. Nothing live changes.

Methods, each scored on the same team-weeks in a table (one kicker per team, regular season, Weeks 3+):
  ours    the live kicker model, scripts/proj/kdst_log.ours() (it mirrors the page's kProjector), walk-forward: each
          week from that season's earlier games and that week's line (games.csv closing line)
  vegas   the team's implied total, (total + its spread) / 2. For MAE only, turned into points by a straight-line fit
          on the seasons before (1999 on); the rank measures use the implied total itself
  sleeper Sleeper's projection: data/archive/sleeper-proj-*.csv.gz (2022-2025, standard scoring = the K_STD_SC keys),
          and 2026 Weeks 13-14 from data/projlog/*-kdst.json (each team's last snapshot that lists it before its game)
Actual: standard kicker points from data/stats (kdst_log.k_points).

Measures, per week then averaged over weeks:
  Gap     FantasyPros' accuracy gap: the union of each method's top 15 and the actual top 15; for each kicker in it,
          |slot points at his projected rank - slot points at his actual rank|, summed. Slot points = the average
          points of the kicker finishing at that rank, over the 3 seasons before (gap_3yr) or the 17 weeks before,
          any season (gap_17wk). Lower is better.
  r, rho  Pearson and Spearman correlation of projection and actual across that week's kickers. Higher is better.
  MAE     mean absolute miss in points. Lower is better.
  top10   the actual average points of each method's top 10 that week. Higher is better.
Paired differences (ours minus the other) get a week-cluster bootstrap, 3,000 resamples, 90% range.
Hand-set numbers (this lab's, not live): top 15, 3 seasons, 17 weeks, top 10 (the request's definitions); Weeks 3+
(the Stage 2 / Stage 3 labs' K window); bootstrap 3,000 / 90% (the lab convention, NOTES section 6).
Window (rule 5): ours vs Vegas on every season the data supports, 2002-2026 Week 14 (lines and stats from 1999; the
3-season slot history needs 1999-2001); the requested 2022-2026 window reported apart. Sleeper only where it exists.
usage: python3 -I run_k_accuracy.py REPO GAMES_CSV OUT_DIR
"""
import glob, importlib.util, json, os, shutil, sys, tempfile
import numpy as np, pandas as pd

REPO, GAMES, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
TOPN, SLOT_SEASONS, SLOT_WEEKS, TOP10, FIRST_WK, NB = 15, 3, 17, 10, 3, 3000
FIRST, LAST_SEASON, LAST_WEEK_CUR = 1999, 2026, 14
rng = np.random.default_rng(41)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
spec = importlib.util.spec_from_file_location("kl", os.path.join(REPO, "scripts/proj/kdst_log.py"))
KL = importlib.util.module_from_spec(spec); spec.loader.exec_module(KL)
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]

# ---------------------------------------------------------------- panel: one row per team-week
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats")); KL.DATA = tmp
rows = []
for y in range(FIRST, LAST_SEASON + 1):
    sf = os.path.join(REPO, f"data/stats/{y}.json")
    if not os.path.exists(sf): continue
    shutil.copy(sf, os.path.join(tmp, "stats", f"{y}.json"))
    gy = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    gl = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line),
           None if pd.isna(r.total_line) else float(r.total_line), r.roof if isinstance(r.roof, str) else None,
           None if pd.isna(r.home_score) else int(r.home_score), None if pd.isna(r.away_score) else int(r.away_score)] for r in gy.itertuples()]
    json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": gl}, open(os.path.join(tmp, "lines.json"), "w"))
    K, _ = KL.load_stats(y)
    act = {}
    for r in K: act[(r["w"], KL.tk(r["tm"]))] = act.get((r["w"], KL.tk(r["tm"])), 0.0) + KL.k_points(r)
    imp = {}
    for r in gy.itertuples():
        if pd.isna(r.spread_line) or pd.isna(r.total_line): continue
        imp[(int(r.week), KL.tk(r.home_team))] = (r.total_line + r.spread_line) / 2
        imp[(int(r.week), KL.tk(r.away_team))] = (r.total_line - r.spread_line) / 2
    weeks = sorted({w for (w, _) in act})
    if y == LAST_SEASON: weeks = [w for w in weeks if w <= LAST_WEEK_CUR]
    for wk in weeks:
        o = KL.ours(y, wk) if wk >= FIRST_WK else {}
        for (w, t), a in act.items():
            if w != wk: continue
            ok = o.get(t)
            rows.append(dict(season=y, week=wk, team=t, actual=a, ours=ok[0] if ok and ok[0] is not None else np.nan, implied=imp.get((wk, t), np.nan)))
shutil.rmtree(tmp, ignore_errors=True)
P = pd.DataFrame(rows)
say(f"# Kicker accuracy backtest, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; offline)")
say(f"panel: {len(P)} team-weeks with a kicker score, {P.season.min()}-{P.season.max()} (2026 through Week {LAST_WEEK_CUR}); actual = standard kicker points (K_STD_SC)")

# Sleeper: archive 2022-2025 (best-projected kicker per team, as the page picks), 2026 Weeks 13-14 from the K / D/ST log
sl = []
for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz"))):
    a = pd.read_csv(f, dtype={"sleeper_id": str}); a = a[a.pos == "K"].copy(); a["season"] = int(f.split("-")[-1][:4]); a["team"] = a.team.map(KL.tk)
    sl.append(a.groupby(["season", "week", "team"], as_index=False).pts_std.max().rename(columns={"pts_std": "sleeper"}))
for f in sorted(glob.glob(os.path.join(REPO, "data/projlog/*-kdst.json"))):
    d = json.load(open(f)); y, w = int(d["season"]), int(d["week"])
    if y != LAST_SEASON or w > LAST_WEEK_CUR: continue
    last = {}
    for s in d["snaps"]:
        for t, v in (s.get("t") or {}).items():
            if t in (s.get("teams") or []) and v[1] is not None: last[KL.tk(t)] = v[1]
    sl.append(pd.DataFrame([dict(season=y, week=w, team=t, sleeper=v) for t, v in last.items()]))
S = pd.concat(sl, ignore_index=True)
P = P.merge(S, on=["season", "week", "team"], how="left")
say("Sleeper rows by season: " + ", ".join(f"{y} {n}" for y, n in P[P.sleeper.notna()].groupby("season").size().items()))

# Vegas in points (MAE only): straight line actual ~ implied on the seasons before (Weeks 3+)
P["vegas"] = np.nan
for y in sorted(P.season.unique()):
    tr = P[(P.season < y) & (P.week >= FIRST_WK) & P.implied.notna()]
    if len(tr) < 500: continue
    b, a0 = np.polyfit(tr.implied, tr.actual, 1)
    m = (P.season == y) & P.implied.notna(); P.loc[m, "vegas"] = a0 + b * P.loc[m, "implied"]

# ---------------------------------------------------------------- slot averages (every kicker who played, all weeks)
P = P.sort_values(["season", "week"]).reset_index(drop=True)
order = [(y, w) for y, w in P[["season", "week"]].drop_duplicates().itertuples(index=False)]
SORTED = {(y, w): np.sort(g.actual.values)[::-1] for (y, w), g in P.groupby(["season", "week"])}
def slot_avg(keys):
    arrs = [SORTED[k] for k in keys if k in SORTED]
    if not arrs: return None
    n = min(len(a) for a in arrs); return np.mean([a[:n] for a in arrs], axis=0)
SLOT3, SLOT17 = {}, {}
for i, (y, w) in enumerate(order):
    SLOT3[(y, w)] = slot_avg([k for k in order if y - SLOT_SEASONS <= k[0] < y])
    SLOT17[(y, w)] = slot_avg(order[max(0, i - SLOT_WEEKS):i])

def gap(proj, actual, slots):
    if slots is None: return np.nan
    n = len(proj); pr = (-proj).argsort().argsort(); ar = pd.Series(-actual).rank(method="min").values.astype(int) - 1
    sel = set(np.where(pr < TOPN)[0]) | set(np.where(ar < TOPN)[0])
    cap = len(slots) - 1
    return float(sum(abs(slots[min(pr[i], cap)] - slots[min(ar[i], cap)]) for i in sel))

def week_scores(df, cols):
    out = []
    for (y, w), g in df.groupby(["season", "week"]):
        if len(g) < TOPN + 2: continue
        a = g.actual.values; rec = dict(season=y, week=w, n=len(g))
        for c in cols:
            p = g[c].values; mc = "vegas" if c == "implied" else c
            rec[f"{c}_gap3"] = gap(p, a, SLOT3.get((y, w))); rec[f"{c}_gap17"] = gap(p, a, SLOT17.get((y, w)))
            rec[f"{c}_r"] = float(np.corrcoef(p, a)[0, 1]); rec[f"{c}_rho"] = float(pd.Series(p).corr(pd.Series(a), method="spearman"))
            rec[f"{c}_top10"] = float(a[(-p).argsort()[:TOP10]].mean())
            rec[f"{c}_mae"] = float(np.abs(g[mc].values - a).mean()) if mc in g and g[mc].notna().all() else np.nan
        out.append(rec)
    return pd.DataFrame(out)

def boot(d):
    d = np.asarray(d, float); d = d[~np.isnan(d)]
    if len(d) < 5: return (np.nan, np.nan)
    b = d[rng.integers(0, len(d), (NB, len(d)))].mean(1); return (np.percentile(b, 5), np.percentile(b, 95))

MEAS = [("gap3", "Gap 3yr", -1), ("gap17", "Gap 17wk", -1), ("r", "Pearson", 1), ("rho", "Spearman", 1), ("mae", "MAE", -1), ("top10", "Top-10 pts", 1)]
def table(W, cols, names, title, groups):
    say(f"\n## {title}")
    say("season  weeks  " + "  ".join(f"{nm:>9}" for _, nm, _ in MEAS for _ in cols).rstrip())
    hdr = "               " + "  ".join(f"{names[c]:>9}" for _ in MEAS for c in cols); say(hdr)
    for lab, m in groups:
        X = W[m]
        if X.empty: continue
        cells = [f"{X[f'{c}_{k}'].mean():9.3f}" for k, _, _ in MEAS for c in cols]
        say(f"{lab:<7} {len(X):>5}  " + "  ".join(cells))
    return W

def diffs(W, base, other, label, m):
    X = W[m]; say(f"\n### {label}: ours minus {other}, per-week mean (full sample) and 90% week-bootstrap range; {len(X)} weeks")
    for k, nm, better in MEAS:
        d = X[f"{base}_{k}"] - X[f"{other}_{k}"]
        if d.notna().sum() == 0: continue
        lo, hi = boot(d); win = (np.sign(d) == better).mean()
        verdict = "ours better" if (better < 0 and hi < 0) or (better > 0 and lo > 0) else ("ours worse" if (better < 0 and lo > 0) or (better > 0 and hi < 0) else "no clear difference")
        say(f"  {nm:<10} {d.mean():+8.3f}  [{lo:+.3f}, {hi:+.3f}]  ours better in {win:.0%} of weeks  -> {verdict}")

# ---------------------------------------------------------------- table A: ours vs Vegas, every season supported
A = P[(P.week >= FIRST_WK) & P.ours.notna() & P.implied.notna() & P.vegas.notna() & (P.season >= FIRST + SLOT_SEASONS)].copy()
WA = week_scores(A, ["ours", "implied"])
say(f"\nTable A population: ours, the implied total and an actual score on the same team-weeks, Weeks {FIRST_WK}+, "
    f"{WA.season.min()}-{WA.season.max()}: {len(A)} team-weeks, {len(WA)} weeks, {WA.season.nunique()} seasons")
grp = [(str(y), WA.season == y) for y in sorted(WA.season.unique()) if y >= 2018] + \
      [("2002-17", WA.season.between(2002, 2017)), ("2022-26", WA.season >= 2022), ("ALL", WA.season > 0)]
table(WA, ["ours", "implied"], {"ours": "ours", "implied": "vegas"}, "Table A: ours vs Vegas implied total (per-week means)", grp)
diffs(WA, "ours", "implied", "Table A, 2022-2026 Week 14", WA.season >= 2022)
diffs(WA, "ours", "implied", "Table A, every season 2002-2026", WA.season > 0)

# ---------------------------------------------------------------- table B: ours vs Sleeper vs Vegas where Sleeper exists
B = A[A.sleeper.notna()].copy()
WB = week_scores(B, ["ours", "sleeper", "implied"])
say(f"\nTable B population: Table A's rows that also have Sleeper's projection: {len(B)} team-weeks, {len(WB)} weeks "
    f"(" + ", ".join(f"{y}: {n}" for y, n in WB.groupby("season").size().items()) + ")")
grp = [(str(y), WB.season == y) for y in sorted(WB.season.unique())] + [("ALL", WB.season > 0)]
table(WB, ["ours", "sleeper", "implied"], {"ours": "ours", "sleeper": "sleeper", "implied": "vegas"}, "Table B: ours vs Sleeper vs Vegas (per-week means)", grp)
diffs(WB, "ours", "sleeper", "Table B, all weeks with Sleeper", WB.season > 0)
diffs(WB, "ours", "implied", "Table B, the same weeks", WB.season > 0)

say("\nNotes: Gap and Top-10 rank the kickers within each table's rows (about 25-32 a week), so Tables A and B aren't on "
    "the same rows and their numbers don't compare. Vegas MAE uses a straight-line conversion fit on earlier seasons. "
    "2026 Weeks 1-12 have no saved Sleeper kicker projection (the K / D/ST log starts at Week 13).")
open(os.path.join(OUT, "k_accuracy_out.txt"), "w").write("\n".join(lines) + "\n")
WA.to_csv(os.path.join(OUT, "k_accuracy_weeks_A.csv"), index=False); WB.to_csv(os.path.join(OUT, "k_accuracy_weeks_B.csv"), index=False)
