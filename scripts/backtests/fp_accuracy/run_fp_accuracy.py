#!/usr/bin/env python3
"""Step 2 of the FantasyPros accuracy lab (shadow, Dec 18 2026; owner: "check all our rankings and projections against
FantasyPros, not just kicker"). Offline; writes only OUT_DIR.

FantasyPros: DynastyProcess's archive of FantasyPros' weekly position rankings (db_fpecr.parquet, ecr_type "wp"),
scraped on Fridays, 2021 on: after Thursday's game, before Sunday's lock. Players who had already played that week are
left out. QB / K / D/ST from the standard pages, RB / WR / TE from the PPR pages.
Ours: QB / RB / WR / TE from dump_ours.py (the live recipe, each season out of sample); the blend, Sleeper's archived
projection + BLEND x (ours - Sleeper), 2022-2025 (Sleeper's archive); K and D/ST from kdst_log.ours() (the site's).
Actual: PPR points (nflverse), K and D/ST standard points (data/stats, kdst_log). Rows: the players FantasyPros ranked
that week that we also projected and that played (each table scores every method on the same rows).

Measures, per position-week, averaged over weeks:
  Gap     FantasyPros' accuracy gap over the union of each ranking's top N and the actual top N: |slot points at the
          ranked spot - slot points at the actual spot|, summed; slot points = the average points of the player finishing
          at that spot at the position over the 3 seasons before. Lower is better.
  rho     Spearman correlation of the ranking with actual points. Higher is better.
  topN    actual average points of the ranking's top N. Higher is better.
N (this lab's, hand-set: a 12-team league's starters): QB 12, RB 24, WR 36, TE 12, K 12, D/ST 12.
Paired differences get a week-cluster bootstrap, 3,000 resamples, 90% range.
usage: python3 -I run_fp_accuracy.py REPO RAW_DIR OURS_PKL FPECR_PARQUET OUT_DIR
"""
import ast, glob, importlib.util, json, os, re, shutil, sys, tempfile
from datetime import timedelta
import numpy as np, pandas as pd

REPO, RAW, OURS, FPECR, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
N = {"QB": 12, "RB": 24, "WR": 36, "TE": 12, "K": 12, "DST": 12}; NB = 3000; FIRST_WK = 3
rng = np.random.default_rng(43)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
TF = {"JAC": "JAX", "LAR": "LA", "OAK": "LV", "LVR": "LV", "SD": "LAC", "STL": "LA", "WSH": "WAS"}; tf = lambda t: TF.get(str(t), str(t))
G = pd.read_csv(os.path.join(RAW, "games.csv"), low_memory=False); G = G[G.game_type == "REG"].copy()
G["gd"] = pd.to_datetime(G.gameday)

# ---------------------------------------------------------------- FantasyPros weekly rankings -> season / week
F = pd.read_parquet(FPECR); F = F[F.ecr_type == "wp"].copy()
F["pos"] = F.pos.replace({"PK": "K"}); F = F[F.pos.isin(N)]
F["sd_"] = pd.to_datetime(F.scrape_date)
F["team"] = F.team.map(tf); F["ecr"] = pd.to_numeric(F.ecr, errors="coerce")
tg = pd.concat([G[["season", "week", "gd", "home_team"]].rename(columns={"home_team": "team"}),
                G[["season", "week", "gd", "away_team"]].rename(columns={"away_team": "team"})]); tg["team"] = tg.team.map(tf)
wk_of = {}
for d in sorted(F.sd_.unique()):
    d = pd.Timestamp(d); g = G[(G.gd > d) & (G.gd <= d + timedelta(days=4))]
    if len(g): wk_of[d] = (int(g.season.mode()[0]), int(g.week.mode()[0]))
F["season"] = F.sd_.map(lambda d: wk_of.get(pd.Timestamp(d), (None, None))[0]); F["week"] = F.sd_.map(lambda d: wk_of.get(pd.Timestamp(d), (None, None))[1])
F = F.dropna(subset=["season", "week", "ecr"]); F["season"] = F.season.astype(int); F["week"] = F.week.astype(int)
F = F[F.season >= 2021]
# leave out teams that had already played that week (Thursday) when the ranking was scraped
F = F.merge(tg, on=["season", "week", "team"], how="left")
F = F[F.gd.isna() | (F.gd > F.sd_)]
F = F.sort_values("ecr").drop_duplicates(["season", "week", "pos", "id" if True else "team"])
say(f"# FantasyPros accuracy lab, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; offline)")
say(f"FantasyPros weekly rankings: {len(F)} rows, {F.groupby(['season', 'week']).ngroups} weeks, seasons {F.season.min()}-{F.season.max()}; "
    "Friday scrapes, teams already played left out")

# ---------------------------------------------------------------- players: ours, blend, actual
O = pd.read_pickle(OURS); O["season"] = O.season.astype(int); O["week"] = O.week.astype(int)
ids = pd.read_csv(os.path.join(RAW, "db_playerids.csv"), low_memory=False)
fp2g = {str(int(a)): b for a, b in zip(pd.to_numeric(ids.fantasypros_id, errors="coerce"), ids.gsis_id) if pd.notna(a) and isinstance(b, str)}
g2s = {g: str(int(s)) for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4]))
                for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
SA = SA[SA.pos.isin(["QB", "RB", "WR", "TE"])].drop_duplicates(["season", "week", "sleeper_id"])
O["sid"] = O.player_id.map(g2s)
O = O.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")
O["blend"] = np.where(O.sl.notna(), O.sl + O.position.map(BLEND) * (O.proj - O.sl), np.nan)
Fp = F[F.pos.isin(["QB", "RB", "WR", "TE"])].assign(player_id=lambda x: x.id.astype(str).map(fp2g)).dropna(subset=["player_id"])
PL = Fp[["season", "week", "pos", "player_id", "ecr"]].merge(
    O[["season", "week", "player_id", "position", "proj", "blend", "sl", "ppr"]], on=["season", "week", "player_id"], how="inner")
PL = PL[(PL.pos == PL.position) & PL.ppr.notna()].rename(columns={"ppr": "actual"}).drop(columns="position")
say(f"players: {len(PL)} rows ranked by FantasyPros, projected by us and played; FantasyPros rows matched {len(PL) / max(1, len(Fp)):.0%}")

# ---------------------------------------------------------------- K / D/ST: ours() and actual, by team-week
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
spec = importlib.util.spec_from_file_location("kl", os.path.join(REPO, "scripts/proj/kdst_log.py"))
KL = importlib.util.module_from_spec(spec); spec.loader.exec_module(KL)
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats")); KL.DATA = tmp
kd = []; kd_hist = []
for y in range(1999, int(F.season.max()) + 1):
    sf = os.path.join(REPO, f"data/stats/{y}.json")
    if not os.path.exists(sf): continue
    shutil.copy(sf, os.path.join(tmp, "stats", f"{y}.json"))
    gy = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    gl = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line),
           None if pd.isna(r.total_line) else float(r.total_line), r.roof if isinstance(r.roof, str) else None,
           None if pd.isna(r.home_score) else int(r.home_score), None if pd.isna(r.away_score) else int(r.away_score)] for r in gy.itertuples()]
    json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": gl}, open(os.path.join(tmp, "lines.json"), "w"))
    K, D = KL.load_stats(y)
    ak = {}
    for r in K: ak[(r["w"], KL.tk(r["tm"]))] = ak.get((r["w"], KL.tk(r["tm"])), 0.0) + KL.k_points(r)
    ad = {(r["w"], KL.tk(r["tm"])): KL.def_points(r) for r in D}
    for (w, t), v in ak.items(): kd_hist.append(dict(season=y, week=w, pos="K", actual=v))
    for (w, t), v in ad.items(): kd_hist.append(dict(season=y, week=w, pos="DST", actual=v))
    if y < 2021: continue
    for wk in sorted({w for (w, _) in ak} | {w for (w, _) in ad}):   # K and D/ST each need only their own score
        if wk < FIRST_WK: continue
        for t, o in KL.ours(y, wk).items():
            if o[0] is not None and (wk, t) in ak: kd.append(dict(season=y, week=wk, pos="K", team=t, proj=o[0], actual=ak[(wk, t)]))
            if o[1] is not None and (wk, t) in ad: kd.append(dict(season=y, week=wk, pos="DST", team=t, proj=o[1], actual=ad[(wk, t)]))
shutil.rmtree(tmp, ignore_errors=True)
KD = pd.DataFrame(kd).merge(F[F.pos.isin(["K", "DST"])][["season", "week", "pos", "team", "ecr"]], on=["season", "week", "pos", "team"], how="inner")
KD["blend"] = np.nan
say(f"K / D/ST: {len(KD)} team-weeks ranked by FantasyPros with ours() and an actual score: " + ", ".join(
    f"{p} {g.season.min()}-{g.season.max()} ({len(g)})" for p, g in KD.groupby("pos")) + " (data/stats has defense rows for 1999-2015 "
    "and 2026 only, so D/ST is scored on 2026)")

# ---------------------------------------------------------------- slot averages: every player at the position, 3 seasons before
hist = []
for y in range(2018, int(F.season.max()) + 1):
    p = os.path.join(RAW, f"stats_{y}.csv")
    if not os.path.exists(p): continue
    s = pd.read_csv(p, low_memory=False, usecols=lambda c: c in ("season", "week", "position", "fantasy_points_ppr", "season_type"))
    if "season_type" in s: s = s[s.season_type == "REG"]
    hist.append(s[s.position.isin(["QB", "RB", "WR", "TE"])].rename(columns={"position": "pos", "fantasy_points_ppr": "actual"}))
H = pd.concat(hist + [pd.DataFrame(kd_hist)], ignore_index=True)
SORTED = {k: np.sort(g.actual.values)[::-1] for k, g in H.groupby(["pos", "season", "week"])}
SLOT = {}
def slots(pos, y):
    if (pos, y) not in SLOT:
        arrs = [a for (p, s, w), a in SORTED.items() if p == pos and y - 3 <= s < y]
        n = min(len(a) for a in arrs) if arrs else 0
        SLOT[(pos, y)] = np.mean([a[:n] for a in arrs], axis=0) if arrs and n else None
    return SLOT[(pos, y)]

def gap(score, actual, sl, n):
    if sl is None: return np.nan
    pr = (-score).argsort().argsort(); ar = pd.Series(-actual).rank(method="min").values.astype(int) - 1
    sel = set(np.where(pr < n)[0]) | set(np.where(ar < n)[0]); cap = len(sl) - 1
    return float(sum(abs(sl[min(pr[i], cap)] - sl[min(ar[i], cap)]) for i in sel))

def scores(df, methods):
    out = []
    for (y, w, pos), g in df.groupby(["season", "week", "pos"]):
        n = N[pos]
        if len(g) < n + 3: continue
        a = g.actual.values; rec = dict(season=y, week=w, pos=pos, n=len(g)); sl = slots(pos, y)
        for m, col in methods.items():
            s = -g.ecr.values if col == "ecr" else g[col].values
            if np.isnan(s).any(): continue
            rec[f"{m}_gap"] = gap(s, a, sl, n); rec[f"{m}_rho"] = float(pd.Series(s).corr(pd.Series(a), method="spearman"))
            rec[f"{m}_top"] = float(a[(-s).argsort()[:n]].mean())
        out.append(rec)
    return pd.DataFrame(out)

def boot(d):
    d = np.asarray(d, float); d = d[~np.isnan(d)]
    if len(d) < 5: return np.nan, np.nan
    b = d[rng.integers(0, len(d), (NB, len(d)))].mean(1); return np.percentile(b, 5), np.percentile(b, 95)

MEAS = [("gap", "Gap", -1), ("rho", "Spearman", 1), ("top", "TopN pts", 1)]
def report(W, a, b, label):
    say(f"\n### {label}: {a} minus {b} (per-week mean; 90% week-bootstrap range; share of weeks {a} better)")
    for pos in ["QB", "RB", "WR", "TE", "K", "DST", "ALL"]:
        X = W if pos == "ALL" else W[W.pos == pos]
        if f"{a}_rho" not in X or X[f"{a}_rho"].notna().sum() < 5: continue
        X = X.dropna(subset=[f"{a}_rho", f"{b}_rho"])   # the gap can be missing (D/ST: no slot history), the rest still count
        cells = []
        for k, nm, better in MEAS:
            d = X[f"{a}_{k}"] - X[f"{b}_{k}"]; lo, hi = boot(d)
            if d.notna().sum() < 5: cells.append(f"{nm} n/a"); continue
            sig = "+" if (better < 0 and hi < 0) or (better > 0 and lo > 0) else ("-" if (better < 0 and lo > 0) or (better > 0 and hi < 0) else " ")
            cells.append(f"{nm} {d.mean():+7.2f} [{lo:+.2f},{hi:+.2f}]{sig} {(np.sign(d) == better).mean():.0%}" if k != "rho" else
                         f"{nm} {d.mean():+.3f} [{lo:+.3f},{hi:+.3f}]{sig} {(np.sign(d) == better).mean():.0%}")
        say(f"  {pos:<4} {len(X):>3} wks  " + "  ".join(cells))
    say("  (+ = clearly better for the first, - = clearly worse, blank = no clear difference)")

def levels(W, methods, label):
    say(f"\n## {label}: per-week means by position (Gap lower better; Spearman, TopN higher better)")
    say("pos   wks  " + "  ".join(f"{m:>12}" for m in methods for _ in range(3)))
    say("           " + "  ".join(f"{nm:>12}" for _ in methods for _, nm, _ in MEAS))
    for pos in ["QB", "RB", "WR", "TE", "K", "DST"]:
        X = W[W.pos == pos].dropna(subset=[f"{m}_rho" for m in methods])
        if X.empty: continue
        say(f"{pos:<4} {len(X):>4}  " + "  ".join(f"{X[f'{m}_{k}'].mean():12.3f}" for m in methods for k, _, _ in MEAS))

# ---------------------------------------------------------------- tables
ALLROWS = pd.concat([PL[["season", "week", "pos", "ecr", "proj", "blend", "actual"]], KD[["season", "week", "pos", "ecr", "proj", "blend", "actual"]]], ignore_index=True)
ALLROWS = ALLROWS[ALLROWS.week >= FIRST_WK]
WA = scores(ALLROWS, {"ours": "proj", "fp": "ecr"})
say(f"\nTable A population: every FantasyPros-ranked row we projected that played, Weeks {FIRST_WK}+, 2021-{ALLROWS.season.max()}: "
    f"{len(ALLROWS)} rows, {WA.groupby(['season', 'week']).ngroups} weeks; 2026 projections from a fit on 2025 and earlier only")
levels(WA, ["ours", "fp"], "Table A, ours vs FantasyPros, 2021-2026")
report(WA, "ours", "fp", "Table A, every season")
for y in sorted(WA.season.unique()):
    say(f"  {y}: " + ", ".join(f"{pos} Gap {X.ours_gap.mean() - X.fp_gap.mean():+.1f}" for pos, X in WA[WA.season == y].groupby("pos")))
B = ALLROWS[ALLROWS.blend.notna()]
WB = scores(B, {"blend": "blend", "ours": "proj", "fp": "ecr"})
say(f"\nTable B population: QB-TE rows with Sleeper's archived projection (the page's blend), 2022-2025: {len(B)} rows")
levels(WB, ["blend", "ours", "fp"], "Table B, the blend (what the page shows) vs ours vs FantasyPros, 2022-2025")
report(WB, "blend", "fp", "Table B")
say("\nNotes: K / D/ST have no blend (the page shows ours()). FantasyPros ranks, it doesn't project points here, so there's no MAE. "
    "Rows are the players FantasyPros ranked, so a player only we liked doesn't count for or against us. D/ST: 2026 only, "
    "and no gap (no D/ST results for 2016-2025 in data/stats, so no slot history).")
open(os.path.join(OUT, "fp_accuracy_out.txt"), "w").write("\n".join(lines) + "\n")
WA.to_csv(os.path.join(OUT, "fp_accuracy_weeks_A.csv"), index=False); WB.to_csv(os.path.join(OUT, "fp_accuracy_weeks_B.csv"), index=False)
