#!/usr/bin/env python3
"""2028 prospect lab: the draft-slot model and Looks 1-3 (PLAN.md revision 5, sections 1, 3, 5 and 6).

First scored run, Dec 21 2026. What it does:
  - builds the D - 2 frame: every WR / RB / TE player-season with an ESPN usage row in snapshot season s, 2013-2023
    (target drafts D = s + 2, 2015-2025; the 2024 snapshot is the holdout and isn't scored here)
  - labels each row: drafted in D - 1 / Round 1 in D / Rounds 2-3 in D / Day 3 in D / not drafted in D (TE pools
    Round 1 into Rounds 2-3)
  - the eligibility rules (too young for D: out; too young for D - 1: that bucket set to 0 and renormalized; rows whose
    outcome the rule makes impossible: dropped, counted and named), the COVID year
  - the base model and the three baselines (base rate, production only, stars only), then Looks 1-3 in order
  - grading on buffered leave-one-season-out (s - 1 and s + 1 out of training), walk-forward through s - 2 as the
    second read (test seasons 2019-2023), bootstrap by recruit cohort and by season (the wider), 20,000 draws, each look
    judged once across positions at 96.7% (Bonferroni 3)
  - the class read's count test: held-out expected Round 1-3 picks per class against the actual count, Spearman, with
    a permutation cut at 5% family-wise over the positions run

Not in this run, and why:
  - QB: its base inputs (passing YPA, rushing share) need the college box scores' passing rows, not in the usage file;
    QB is added before the page, with the same rules.
  - Look 4 (direct hit model) waits for jan_ideas_lab test 5 and a free slot; hit odds from slot buckets need the
    January Years 1-3 labels (P-04), so P(hit) and Look 6 (class hit spread) wait for those labels too.
  - Look 5 (WR cohort breakout count) is reported beside the WR class test; it's built in the next pass.

Usage: python3 -I scripts/backtests/prospects_2028/lab.py <repo root> <cache dir> <nflverse dir>
"""
import io
import os
import runpy
import sys
from contextlib import redirect_stdout

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT, CACHE, NFLV = sys.argv[1], sys.argv[2], sys.argv[3]
# --covid-sub: the first run's rule (years used minus 1 for players enrolled by 2020), kept only to reproduce the
# Dec 21 confirmation; the filed rule since Fable review 10 is no subtraction (registered as Look 7, a correction)
COVID_SUB = "--covid-sub" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
C = 0.3                      # PLAN section 5: reused from y2_model.py (NUMBERS N22, no comparison: rework list)
SNAP = range(2014, 2024)     # scored snapshot seasons 2014-2023; 2013 dropped (a data limit, Fable review 10b: its blank-
                             # position rows drop out by outcome, 268 of 269 with no later season); 2024 is the holdout
WF_FIRST = 2020              # walk-forward: five seasons behind and the one-season lag (train through s - 2)
HOLDOUT = 2024
NDRAW = 20000                # PLAN section 5 (Fable 8d)
LOOK_ALPHA = 0.05 / 3        # one-sided, Bonferroni 3 -> a 96.7% two-sided range
MIN_G, MIN_G_2020 = 6, 0.5   # a production season: 6 games (N52, reused); 2020: half the team's games (Fable 8)
RNG = np.random.default_rng(2028)

# --- the outcome-free checks' frame (runs checks.py, keeps its output in the log) ---
buf = io.StringIO()
argv0 = sys.argv
sys.argv = [os.path.join(HERE, "checks.py"), ROOT, CACHE, NFLV]
with redirect_stdout(buf):
    G = runpy.run_path(os.path.join(HERE, "checks.py"))
sys.argv = argv0
open(os.path.join(OUT, "lab_checks_log.txt"), "w").write(buf.getvalue())
U, D, R, P1, norm = G["U"], G["D"], G["R"], G["P1"], G["norm"]
print("STAMP: run Dec 21 2026 on the outcome-free checks' frame (out/lab_checks_log.txt); WR / RB / TE; "
      f"snapshot seasons {SNAP.start}-{SNAP.stop - 1} ({len(SNAP)}), target drafts {SNAP.start + 2}-{SNAP.stop + 1}; "
      f"holdout snapshot {HOLDOUT} not scored")

# --- per-player readings of the high-school class, for every spine player (the plan's rule) ---
pl = P1[["player_id", "nk", "pos_team_id", "first_season"]].copy()
m = pl.merge(R[["nk", "season", "team_id", "grade", "stars", "recruit_id"]], on="nk", how="inner")
m = m[(m.season >= m.first_season - 2) & (m.season <= m.first_season)]
team_m = m[m.team_id == m.pos_team_id].sort_values("season").groupby("player_id").head(1)
rest = m[~m.player_id.isin(team_m.player_id)]
one = rest.groupby("player_id").recruit_id.nunique()
fall = rest[rest.player_id.isin(one[one == 1].index)].sort_values("season").groupby("player_id").head(1)
rec = pd.concat([team_m, fall]).set_index("player_id")
hs_recruit = rec.season
RR = U.dropna(subset=["r_cn"]).query("r_how == 'team'").assign(hs=lambda d: d.season - d.r_cn + 1)
hs_roster = RR.groupby("player_id").hs.min()
hs_first = P1.set_index("player_id").first_season.where(lambda s: s > 2009)   # 2009 is left-censored
PP = pd.DataFrame({"hs_recruit": hs_recruit, "hs_roster": hs_roster, "hs_first": hs_first})
base_rc = PP[["hs_recruit", "hs_first"]].min(axis=1)
PP["hs"] = np.where(PP.hs_recruit.notna(),
                    np.where(PP.hs_roster.notna() & (PP.hs_roster <= base_rc - 2), PP.hs_roster, base_rc),
                    PP[["hs_roster", "hs_first"]].min(axis=1))
juco = PP.hs_recruit.notna() & (PP.hs_recruit - PP[["hs_roster", "hs_first"]].min(axis=1) >= 2)

# recruit rank from grade: within each recruit class, across positions, highest first, ties averaged (PLAN section 5)
R2 = R.copy()
R2["rank"] = R2.groupby("season").grade.rank(ascending=False, method="average")
rk = R2.set_index("recruit_id")["rank"]
PP["lrank"] = np.log(rec.recruit_id.map(rk))
PP.loc[juco[juco].index, "lrank"] = np.nan               # a JUCO row: unrated for Look 1
PP["unrated"] = PP.lrank.isna() & PP.hs.ge(2008)          # his class is in the file but he has no usable grade
PP["nofile"] = PP.lrank.isna() & ~PP.unrated              # before the file, or no reading at all
PP["stars"] = rec.stars

# --- the frame ---
F = U[U.position_group.isin(["WR", "RB", "TE", "QB"]) & U.season.between(2013, HOLDOUT + 2)].copy()   # + the 2025 forward board and the 2026 (2028-draft) board
F = F.sort_values("yds", ascending=False).drop_duplicates(["player_id", "season"])   # one row per player-season
tot = U.groupby(["season", "pos_team_id"]).agg(t_rec=("receiving_yards", "sum"), t_rush=("rush_yards", "sum"),
                                               t_g=("games", "max")).reset_index()
F = F.merge(tot, on=["season", "pos_team_id"], how="left")
full = np.where(F.season == 2020, F.games >= MIN_G_2020 * F.t_g, F.games >= MIN_G)
F["share"] = np.where(F.position_group == "RB",
                      (F.rush_yards.fillna(0) + F.receiving_yards.fillna(0)) / (F.t_rec + F.t_rush),
                      F.receiving_yards.fillna(0) / F.t_rec)
F["share"] = np.where(full, F.share.clip(0, 1), 0.0)
F["short"] = (~full).astype(float)
# --- QB inputs (PLAN section 5: qb_model.py's rushing share, and YPA), from the college box scores, all-star games
# dropped first (Fable review 10b). The rushing share is qb_model.py's own form on the path without play-by-play
# sacks (0.795 x his rushing yards per game / his team's per game + 0.079; qb_model.py L198-199), used for every
# season so the scale is the same in all of them (the sack files are ~0.5 GB a season, too big for this workspace).
BOX = os.environ.get("P28_BOX", "/home/claude/work/p28box")
raw_u = pd.concat([pd.read_csv(os.path.join(CACHE, f"usage_players_{y}.csv"), low_memory=False, usecols=["pos_team", "pos_team_id"])
                   for y in range(2014, 2027)])
star_ids = set(raw_u[raw_u.pos_team.fillna("").str.contains(G["ALLSTAR"])].pos_team_id.dropna().astype(int))
QB = []
for y in range(2014, HOLDOUT + 3):
    pb = pd.read_csv(os.path.join(BOX, f"pbox_{y}.csv.gz"), low_memory=False)
    tb = pd.read_csv(os.path.join(BOX, f"tbox_{y}.csv.gz"), low_memory=False)
    pb, tb = pb[~pb.team_id.isin(star_ids)], tb[~tb.team_id.isin(star_ids)]
    pb["att"] = pd.to_numeric(pb["completions/passingAttempts"].astype(str).str.split("/").str[1], errors="coerce")
    pb["py"] = pd.to_numeric(pb.passingYards, errors="coerce")
    pb["ry"] = pd.to_numeric(pb.rushingYards, errors="coerce")
    g = pb.groupby(["season", "athlete_id", "team_id", "game_id"]).agg(att=("att", "sum"), py=("py", "sum"), ry=("ry", "sum")).reset_index()
    tb["try"] = pd.to_numeric(tb.rushingYards, errors="coerce")
    tg = tb.dropna(subset=["try"]).groupby(["season", "team_id"]).agg(tg=("game_id", "nunique"), tryd=("try", "sum")).reset_index()
    ps = g.groupby(["season", "athlete_id", "team_id"]).agg(qg=("game_id", "nunique"), att=("att", "sum"), py=("py", "sum"), ry=("ry", "sum")).reset_index()
    ps = ps.merge(tg, on=["season", "team_id"]).sort_values("att", ascending=False).drop_duplicates(["season", "athlete_id"])
    QB.append(ps)
QB = pd.concat(QB)
QB["qshare"] = np.where(QB.tryd > 0, 0.795 * (QB.ry / QB.qg) / (QB.tryd / QB.tg) + 0.079, np.nan)
QB["ypa"] = np.where(QB.att > 0, QB.py / QB.att, np.nan)
QB["qfull"] = np.where(QB.season == 2020, QB.qg >= MIN_G_2020 * QB.tg, QB.qg >= MIN_G)
F = F.merge(QB[["season", "athlete_id", "qshare", "ypa", "qfull"]].rename(columns={"athlete_id": "player_id"}),
            on=["player_id", "season"], how="left")
isq = F.position_group == "QB"
qok = isq & F.qfull.fillna(False).astype(bool) & F.qshare.notna()
F.loc[isq, "share"] = np.where(qok[isq], F.loc[isq, "qshare"], 0.0)
F.loc[isq, "short"] = (~qok[isq]).astype(float)
F["ypa"] = np.where(qok & F.ypa.notna(), F.ypa.clip(0, 20), 0.0)   # no pass attempts in a full season: 0
print(f"QB rows {isq.sum():,}; with a 6-game box-score season {qok.sum():,}; all-star team ids dropped from the box "
      f"scores: {sorted(star_ids)}")
F = F.merge(PP, left_on="player_id", right_index=True, how="left")
F["D"] = F.season + 2
F["years_at_D"] = F.D - F.hs
F["yrs_used"] = F.season - F.hs + 1 - (((F.season >= 2020) & (F.hs <= 2020)).astype(float) if COVID_SUB else 0.0)
F["true_class"] = F.season - F.hs + 1   # years since high school at s (the draft clock; COVID didn't change it)
# Look 8 (Fable review 10b, one form filed before scoring): separate terms for class 2, 3, 4 and 5+, replacing the
# straight-line years-used term; a player with no reading gets the oldest group (as yrs_used's fill does)
_tc = F.true_class.fillna(F.true_class.max())
for k_, lo_, hi_ in (("c3", 3, 3), ("c4", 4, 4), ("c5", 5, 99)):   # class 2 is the reference
    F[k_] = _tc.between(lo_, hi_).astype(float)
prior_team = U.sort_values("season").groupby("player_id")[["season", "pos_team_id"]].apply(lambda d: list(zip(d.season, d.pos_team_id)))
F["transfer"] = [float(any(ss < s and tt != tm for ss, tt in prior_team.get(p, []))) for p, s, tm in zip(F.player_id, F.season, F.pos_team_id)]
TT = pd.read_csv(os.path.join(ROOT, "data", "college", "cfb_team_talent.csv.gz"))
TT["tpct"] = TT.groupby("season").talent_composite.rank(pct=True)
F = F.merge(TT[["season", "team_id", "tpct"]].rename(columns={"team_id": "pos_team_id"}), on=["season", "pos_team_id"], how="left")
F["tpct_miss"] = F.tpct.isna().astype(float)
F["tpct"] = F.tpct.fillna(0.0)
F["era21"] = (F.season >= 2021).astype(float)

# labels
pick = D.dropna(subset=["link"]).sort_values("season").drop_duplicates("link").set_index("link")
F["dy"] = F.player_id.map(pick.season)
F["drd"] = F.player_id.map(pick["round"])
lab = np.full(len(F), "none", dtype=object)
lab[(F.dy == F.D - 1).values] = "early"
inD = (F.dy == F.D).values
lab[inD & (F.drd == 1).values] = "r1"
lab[inD & F.drd.between(2, 3).values] = "r23"
lab[inD & (F.drd >= 4).values] = "d3"
F["y"] = lab
F.loc[(F.position_group == "TE") & (F.y == "r1"), "y"] = "r23"   # TE pools Round 1 into Rounds 2-3
F = F[~(F.dy < F.D - 1)]   # drafted before D - 1 can't have a row at s; guard only
# eligibility
young = F.years_at_D < 3
print(f"\nrows: {len(F):,} player-seasons; too young for D (out, belong on a later board): {young.sum():,}")
F = F[~young].copy()
F["can_early"] = ~(F.years_at_D - 1 < 3)   # three years out at D - 1
imp = F[(F.y == "early") & ~F.can_early]
print(f"rows the rule makes impossible (dropped, named): {len(imp)}")
for r in imp.itertuples():
    print(f"   {r.season} {r.position_group} {r.player_name} ({r.pos_team}): drafted {int(r.dy)}, HS class {r.hs}")
F = F[~((F.y == "early") & ~F.can_early)].copy()
F["cohort"] = F.hs.fillna(0).astype(int)

CLS = {"WR": ["early", "r1", "r23", "d3", "none"], "RB": ["early", "r1", "r23", "d3", "none"], "TE": ["early", "r23", "d3", "none"],
       "QB": ["early", "r1", "r23", "d3", "none"]}
ACTIVE = ["WR", "RB", "TE"]   # the looks were judged on these; QB takes the final forms (Fable review 10c)
Fs = F[F.season.isin(SNAP)]
print("\noutcome mix, scored seasons (rows per bucket):")
print(pd.crosstab([Fs.position_group], Fs.y).to_string())

BASE = ["share", "short", "yrs_used", "transfer"]
LOOKS = [("L1 recruit rank", ["lrank_f", "unrated", "nofile"]), ("L2 team talent", ["tpct", "tpct_miss"]),
         ("L3 2021+ era", ["era21"])]
F["lrank_f"] = F.lrank.fillna(F.lrank.max())   # no grade: the bottom rank, with its flag
F["unrated"] = F.unrated.fillna(False).astype(float)
F["nofile"] = F.nofile.fillna(True).astype(float)   # no reading at all counts as no file
F["yrs_used"] = F.yrs_used.fillna(F.yrs_used.max())


def fit_pred(tr, te, cols, classes):
    if not cols:   # base rate
        p = tr.y.value_counts(normalize=True).reindex(classes).fillna(1e-6).values
        P = np.tile(p, (len(te), 1))
    else:
        sc = StandardScaler().fit(tr[cols].values)
        lr = LogisticRegression(C=C, max_iter=3000).fit(sc.transform(tr[cols].values), tr.y.values)
        P = np.zeros((len(te), len(classes)))
        P[:, [classes.index(c) for c in lr.classes_]] = lr.predict_proba(sc.transform(te[cols].values))
    if "early" in classes:   # too young for D - 1: that bucket is 0, the rest renormalized (a rule, not a fit)
        e = classes.index("early")
        P[~te.can_early.values, e] = 0.0
    P = np.clip(P, 1e-9, None)
    return P / P.sum(1, keepdims=True)


def run(cols, scheme):
    """held-out probabilities and per-row log loss, all positions; scheme 'buffered' or 'wf'"""
    out = []
    for pos, classes in CLS.items():
        if pos not in ACTIVE:
            continue
        Fp = F[F.position_group == pos]
        cols_p = cols + (["ypa"] if pos == "QB" and "share" in cols else [])
        for s in SNAP:
            if scheme == "buffered":
                tr = Fp[Fp.season.isin(SNAP) & ~Fp.season.isin([s - 1, s, s + 1])]
            else:
                if s < WF_FIRST:
                    continue
                tr = Fp[Fp.season.between(SNAP.start, s - 2)]
            te = Fp[Fp.season == s]
            if te.empty:
                continue
            P = fit_pred(tr, te, cols_p, classes)
            yi = np.array([classes.index(v) for v in te.y])
            ll = -np.log(P[np.arange(len(te)), yi])
            o = te[["player_id", "season", "position_group", "cohort", "y", "true_class", "unrated", "nofile"]].copy()
            o["ll"] = ll
            o["p_r13"] = P[:, [classes.index(c) for c in classes if c in ("r1", "r23")]].sum(1)
            out.append(o)
    return pd.concat(out, ignore_index=True)


def boot_range(diff, groups, alpha):
    g = pd.Series(diff).groupby(groups.values)
    sums, cnt = g.sum().values, g.size().values
    idx = RNG.integers(0, len(sums), size=(NDRAW, len(sums)))
    d = sums[idx].sum(1) / cnt[idx].sum(1)
    return np.quantile(d, alpha), np.quantile(d, 1 - alpha)


def compare(name, a_cols, b_cols, alpha=LOOK_ALPHA):
    """b against a: mean log loss difference per row (b - a; below 0 = b better), both reads"""
    res = {}
    for scheme in ("buffered", "wf"):
        A, B = run(a_cols, scheme), run(b_cols, scheme)
        diff = (B.ll - A.ll).values
        pt = diff.mean()
        lo1, hi1 = boot_range(diff, A.cohort, alpha)
        lo2, hi2 = boot_range(diff, A.season, alpha)
        lo, hi = min(lo1, lo2), max(hi1, hi2)
        seasons_better = (pd.Series(diff).groupby(A.season.values).mean() < 0).sum()
        pos = pd.Series(diff).groupby(A.position_group.values).mean().round(4).to_dict()
        res[scheme] = (pt, lo, hi, seasons_better, A.season.nunique(), pos)
    b, w = res["buffered"], res["wf"]
    passed = b[2] < 0 and w[0] < 0
    print(f"   {name}: buffered {b[0]:+.4f} per row [{b[1]:+.4f}, {b[2]:+.4f}] (wider of cohort / season bootstrap), "
          f"better in {b[3]} of {b[4]} seasons; by position {b[5]} | walk-forward {w[0]:+.4f} "
          f"({w[3]} of {w[4]} seasons) -> {'PASS' if passed else 'no pass'}")
    return passed


print(f"\n== baselines and the base model (buffered held-out log loss per row; fit C {C}; {NDRAW:,} draws)")
for nm, cols in (("base rate", []), ("production only", ["share", "short"]), ("stars only", ["lrank_f", "unrated", "nofile"]),
                 ("base model", BASE)):
    r = run(cols, "buffered")
    print(f"   {nm:16s} {r.ll.mean():.4f}  by position " + str(r.groupby('position_group').ll.mean().round(4).to_dict()))
print("\n== the base model against each baseline (b - a; 90% range, one test each, printed for the section 6 bar)")
for nm, cols in (("base rate", []), ("production only", ["share", "short"]), ("stars only", ["lrank_f", "unrated", "nofile"])):
    compare(f"base model vs {nm}", cols, BASE, alpha=0.05)

print(f"\n== Looks 1-3, in order, each against the model with the earlier passes (96.7% range, Bonferroni 3)")
cur = list(BASE)
for nm, cols in LOOKS:
    if compare(nm, cur, cur + cols):
        cur = cur + cols
print(f"   final draft-slot model inputs: {cur}")
print("\n   report line (Fable 10b): recruit rank given team talent, 90% range")
compare("rank given talent", [c for c in cur if c not in ("lrank_f", "unrated", "nofile")], cur, alpha=0.05)
compare("talent given rank", [c for c in cur if c not in ("tpct", "tpct_miss")], cur, alpha=0.05)

print("\n== Look 8: class-year terms (2 reference, 3, 4, 5+) in place of the straight-line years used, on the final "
      "model (98.75% one-sided bound: Bonferroni 4, the fourth test in the family)")
cur8 = [c for c in cur if c != "yrs_used"] + ["c3", "c4", "c5"]
L8 = compare("L8 class-year terms", cur, cur8, alpha=0.05 / 4)
for nm, a, b in (("before", cur, None), ("after", cur8, None)):
    h = run(a, "buffered"); h["act"] = h.y.isin(["r1", "r23"]).astype(float)
    t = h.groupby("true_class").agg(exp=("p_r13", "sum"), act=("act", "sum"))
    print(f"   {nm}: expected / actual Round 1-3 by true class: " + "; ".join(f"{int(k)}: {r.exp:.1f} / {int(r.act)}" for k, r in t.iterrows() if r.act + r.exp >= 1))
if L8:
    cur = cur8
    print("   Look 8 passes; the final model takes the class-year terms. Looks 1-2 on the new base, for the record:")
    compare("L1 on the new base", [c for c in cur if c not in ("lrank_f", "unrated", "nofile")], cur, alpha=0.05)
    compare("L2 on the new base", [c for c in cur if c not in ("tpct", "tpct_miss")], cur, alpha=0.05)
print(f"   final draft-slot model inputs: {cur}")

print("\n== diagnostics (Fable review 10)")
Hc = run(cur, "buffered")
Hc["act"] = Hc.y.isin(["r1", "r23"]).astype(float)
t = Hc[Hc.season.isin([2020, 2021])].groupby(["season", "true_class"]).agg(exp=("p_r13", "sum"), act=("act", "sum"), n=("act", "size"))
print("   snapshots 2020-2021, expected vs actual Round 1-3 picks by true class year (years since HS at s):")
print("   " + t.round(1).to_string().replace("\n", "\n   "))
t2 = Hc[~Hc.season.isin([2020, 2021])].groupby("true_class").agg(exp=("p_r13", "sum"), act=("act", "sum"), n=("act", "size"))
print("   other snapshots, same: " + "; ".join(f"class {int(k)}: {r.exp:.1f} / {int(r.act)} (n {int(r.n)})" for k, r in t2.iterrows()))
# L1 split: rated only, flags alone vs rank alone, and a placebo (rank shuffled among rated players within each season)
def look_ll(cols_a, cols_b, rows=None):
    A, B = run(cols_a, "buffered"), run(cols_b, "buffered")
    d = B.ll - A.ll
    if rows is not None:
        d = d[rows(A)]
    return d.mean(), len(d)
base_noL1 = [c for c in cur if c not in ("lrank_f", "unrated", "nofile")]
dr, nr = look_ll(base_noL1, cur, lambda A: (A.unrated == 0) & (A.nofile == 0))
print(f"   L1 on rated players only: {dr:+.4f} per row (n {nr:,})")
df_, _ = look_ll(base_noL1, base_noL1 + ["unrated", "nofile"])
dk, _ = look_ll(base_noL1, base_noL1 + ["lrank_f"])
print(f"   flags alone {df_:+.4f} per row; rank alone {dk:+.4f}; both (L1) {look_ll(base_noL1, cur)[0]:+.4f}")
keep = F["lrank_f"].copy()
rated = (F.unrated == 0) & (F.nofile == 0)
F.loc[rated, "lrank_f"] = F[rated].groupby("season").lrank_f.transform(lambda x: x.sample(frac=1, random_state=7).values)
dp, _ = look_ll(base_noL1 + ["unrated", "nofile"], cur)
F["lrank_f"] = keep
print(f"   placebo (rank shuffled among rated players within each season), on top of the flags: {dp:+.4f} per row "
      f"(should be about 0; the real rank on top of the flags: {look_ll(base_noL1 + ['unrated', 'nofile'], cur)[0]:+.4f})")
miss = F[F.season.isin(SNAP)].groupby("season").tpct_miss.mean().round(3).to_dict()
print(f"   team talent missing share by season: {miss}")
later = set(U[U.season > 2013].player_id)
b13 = U[(U.season == 2013) & U.position_group.isna()]
print(f"   2013 blank-position rows: {len(b13)}; the player has a later season: {b13.player_id.isin(later).sum()}, "
      f"no later season: {(~b13.player_id.isin(later)).sum()} (2013 is dropped from the scored seasons)")
for yy in range(2014, 2024):
    b = U[(U.season == yy) & U.position_group.isna()]
    lat = set(U[U.season > yy].player_id)
    print(f"   {yy} blank-position rows: {len(b)}, with a later season {b.player_id.isin(lat).sum()}, without {(~b.player_id.isin(lat)).sum()}")
# WR drift watch (Fable 10b): expected vs actual for rated and unrated players by season
w = Hc[Hc.position_group == "WR"].assign(rated=lambda d: np.where((d.unrated == 0) & (d.nofile == 0), "rated", "unrated/no file"))
tw = w.groupby(["season", "rated"]).agg(exp=("p_r13", "sum"), act=("act", "sum")).unstack()
print("   WR expected / actual Round 1-3, rated vs unrated, by snapshot: " + "; ".join(
    f"{s}: {tw.loc[s, ('exp', 'rated')]:.1f}/{int(tw.loc[s, ('act', 'rated')])} rated, {tw.loc[s, ('exp', 'unrated/no file')]:.1f}/{int(tw.loc[s, ('act', 'unrated/no file')])} unrated"
    for s in tw.index))

print("\n== QB on the final forms (no looks judged on QB; Fable review 10c): its section 6 bar")
ACTIVE = ["QB"]
qb_bar = [compare(f"QB final model vs {nm}", cols, cur, alpha=0.05) for nm, cols in
          (("base rate", []), ("production only", ["share", "short"]), ("stars only", ["lrank_f", "unrated", "nofile"]))]
print(f"   QB {'passes' if all(qb_bar) else 'fails'} the section 6 bar against all three baselines"
      f"{'' if all(qb_bar) else ' -> QB stays off the page in 2027 (no fix this year)'}")
ACTIVE = ["WR", "RB", "TE", "QB"]

print("\n== the class read's count test: held-out expected Round 1-3 picks per class vs actual (buffered, four positions)")
H = run(cur, "buffered")
H["act"] = H.y.isin(["r1", "r23"]).astype(float)
rows = []
for pos in CLS:
    h = H[H.position_group == pos].groupby("season").agg(exp=("p_r13", "sum"), act=("act", "sum"))
    rho = spearmanr(h.exp, h.act).statistic
    perm = np.array([spearmanr(h.exp, RNG.permutation(h.act.values)).statistic for _ in range(NDRAW)])
    rows.append((pos, h, rho, perm))
k = 4   # the plan's family: four positions
for pos, h, rho, perm in rows:
    c = np.quantile(perm, 1 - 0.05 / k)
    print(f"   {pos}: rank correlation {rho:+.2f} over {len(h)} classes (drafts {h.index.min() + 2}-{h.index.max() + 2}); "
          f"cut {c:+.2f} (5% family-wise over {k} positions) -> {'PASS' if rho > c else 'no pass'}")
    print("      expected / actual by draft: " + "; ".join(f"{s + 2}: {e:.1f} / {int(a)}" for s, (e, a) in h.iterrows()))

print("\n== section 6 bar: the final draft-slot model against each baseline (90% range), WR / RB / TE together, and calibration")
ACTIVE = ["WR", "RB", "TE"]
for nm, cols in (("base rate", []), ("production only", ["share", "short"]), ("stars only", ["lrank_f", "unrated", "nofile"])):
    compare(f"final model vs {nm}", cols, cur, alpha=0.05)
ACTIVE = ["WR", "RB", "TE", "QB"]
for pos in CLS:
    h = H[H.position_group == pos].copy()
    h["dec"] = pd.qcut(h.p_r13.rank(method="first"), 10, labels=False)
    t = h.groupby("dec").agg(pred=("p_r13", "mean"), obs=("act", "mean"), n=("act", "size"))
    print(f"   {pos} P(Round 1-3 in D), held-out deciles (pred / obs): " +
          "; ".join(f"{100 * a:.1f}/{100 * b:.1f}" for a, b in zip(t.pred, t.obs)) + f"  (n {int(t.n.iloc[0])} a decile)")
    top = h.nlargest(max(1, len(h) // 100), "p_r13")
    print(f"      top 1%: predicted {100 * top.p_r13.mean():.1f}%, observed {100 * top.act.mean():.1f}% (n {len(top)})")
print(f"\nrule: years used {'minus 1 for players enrolled by 2020 (the first run, --covid-sub)' if COVID_SUB else 'with no COVID subtraction (filed since Fable review 10)'}")


# --- the freeze (Fable review 10c): fit each position's final model on every scored season (2014-2023), write the
# model and the two boards it scores (the 2024 holdout snapshot for the 2026 draft, the 2025 forward board for the
# 2027 draft) to files, in one commit, before either is graded. --freeze only; outcomes aren't read for either board.
if "--freeze" in sys.argv:
    import json, subprocess
    sha = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    model, boards = {"built_on_commit": sha, "seasons": [SNAP.start, SNAP.stop - 1], "C": C, "inputs": cur, "positions": {}}, []
    for pos, classes in CLS.items():
        cols_p = cur + (["ypa"] if pos == "QB" else [])
        tr = F[(F.position_group == pos) & F.season.isin(SNAP)]
        sc = StandardScaler().fit(tr[cols_p].values)
        lr = LogisticRegression(C=C, max_iter=3000).fit(sc.transform(tr[cols_p].values), tr.y.values)
        model["positions"][pos] = {"inputs": cols_p, "classes": lr.classes_.tolist(), "mean": sc.mean_.round(6).tolist(),
                                   "scale": sc.scale_.round(6).tolist(), "coef": lr.coef_.round(6).tolist(),
                                   "intercept": lr.intercept_.round(6).tolist(), "train_rows": int(len(tr))}
        for snap, tag in ((HOLDOUT, "holdout 2024 -> 2026 draft"), (HOLDOUT + 1, "forward 2025 -> 2027 draft")):
            te = F[(F.position_group == pos) & (F.season == snap)]
            P = fit_pred(tr, te, cols_p, classes)
            b = te[["player_id", "player_name", "pos_team", "season", "position_group", "true_class"]].copy()
            for j, c in enumerate(classes):
                b[f"p_{c}"] = P[:, j].round(5)
            b["p_r13"] = b[[f"p_{c}" for c in classes if c in ("r1", "r23")]].sum(1).round(5)
            b["board"] = tag
            boards.append(b)
    json.dump(model, open(os.path.join(OUT, "frozen_model.json"), "w"), indent=1)
    B = pd.concat(boards)
    B[B.board.str.startswith("holdout")].drop(columns="board").to_csv(os.path.join(OUT, "frozen_holdout_2024.csv"), index=False)
    B[B.board.str.startswith("forward")].drop(columns="board").to_csv(os.path.join(OUT, "frozen_forward_2025.csv"), index=False)
    ex = B.groupby(["board", "position_group"]).p_r13.sum().round(1).unstack()
    print(f"\n== FROZEN on commit {sha}: out/frozen_model.json, out/frozen_holdout_2024.csv, out/frozen_forward_2025.csv")
    print("   expected Round 1-3 picks by board (filed before any grading):\n   " + ex.to_string().replace("\n", "\n   "))
    print("   filed prediction (Fable 10c): if the WR drift is real, WR expected picks run below actual for the 2026 draft.")

# --- the holdout, scored once (PLAN section 6.3; --score-holdout, after the freeze commit). It reads the frozen board,
# never refits it. A miss at a position: the holdout's log loss is worse than the base rate's, or its actual Round 1-3
# count falls outside the class total's 97.5% range (fit uncertainty, by refits on resampled seasons, plus outcome
# chance). One class can only veto.
if "--score-holdout" in sys.argv:
    Z = pd.read_csv(os.path.join(OUT, "frozen_holdout_2024.csv"))
    print("\n== THE HOLDOUT, scored once: the 2024 snapshot against the 2025 (early) and 2026 drafts, frozen board "
          "out/frozen_holdout_2024.csv")
    for pos, classes in CLS.items():
        te = F[(F.position_group == pos) & (F.season == HOLDOUT)]
        z = Z[Z.position_group == pos].set_index("player_id").loc[te.player_id]
        P = z[[f"p_{c}" for c in classes]].values
        yi = np.array([classes.index(v) for v in te.y])
        ll = -np.log(np.clip(P[np.arange(len(te)), yi], 1e-12, None)).mean()
        tr = F[(F.position_group == pos) & F.season.isin(SNAP)]
        Pb = fit_pred(tr, te, [], classes)
        llb = -np.log(Pb[np.arange(len(te)), yi]).mean()
        act = te.y.isin(["r1", "r23"]).sum()
        cols_p = cur + (["ypa"] if pos == "QB" else [])
        sims = []
        seasons = np.array(list(SNAP))
        for _ in range(300):
            pick_s = RNG.choice(seasons, size=len(seasons), replace=True)
            trb = pd.concat([tr[tr.season == s_] for s_ in pick_s])
            if trb.y.nunique() < len(set(tr.y)):
                continue
            Pr = fit_pred(trb, te, cols_p, classes)
            p13 = Pr[:, [classes.index(c) for c in classes if c in ("r1", "r23")]].sum(1)
            sims.extend((RNG.random((20, len(p13))) < p13).sum(1).tolist())
        lo, hi = np.quantile(sims, [0.0125, 0.9875])
        miss = ll > llb or not (lo <= act <= hi)
        print(f"   {pos}: rows {len(te):,}; log loss {ll:.4f} vs base rate {llb:.4f}; Round 1-3 expected "
              f"{z.p_r13.sum():.1f}, actual {act}, 97.5% range {lo:.0f}-{hi:.0f} -> {'MISS (veto)' if miss else 'holds'}")


# --- the 2028 board (--board-2028): the 2026 snapshot scored by the FROZEN model file (no refit; Fable review 10e).
# Tiers on P(Rounds 1-3 in 2028), set from the odds scale before this board was built (PLAN section 8):
TIERS = ((0.25, "watch"), (0.10, "maybe"), (0.0, "longshot"))
if "--board-2028" in sys.argv:
    import json
    M = json.load(open(os.path.join(OUT, "frozen_model.json")))
    sched = pd.read_csv(os.path.join(CACHE.replace("p28cache", "cfbcache"), "cfb_schedule_2026.csv"), low_memory=False)
    last = sched[sched.status == "STATUS_FINAL"].game_date.max()
    out = []
    for pos, m in M["positions"].items():
        te = F[(F.position_group == pos) & (F.season == 2026)].copy()
        X = (te[m["inputs"]].values - np.array(m["mean"])) / np.array(m["scale"])
        z = X @ np.array(m["coef"]).T + np.array(m["intercept"])
        P = np.exp(z - z.max(1, keepdims=True)); P /= P.sum(1, keepdims=True)
        cl = m["classes"]
        if "early" in cl:
            P[~te.can_early.values, cl.index("early")] = 0.0
            P /= P.sum(1, keepdims=True)
        for j, c in enumerate(cl):
            te[f"p_{c}"] = P[:, j]
        te["p_r13_2028"] = te[[f"p_{c}" for c in cl if c in ("r1", "r23")]].sum(1)
        te["p_drafted_2027"] = te["p_early"]
        out.append(te)
    Bd = pd.concat(out)
    Bd["tier"] = [next(t for lo, t in TIERS if p >= lo) for p in Bd.p_r13_2028]
    keep = ["player_name", "position_group", "pos_team", "true_class", "hs_recruit", "hs_roster", "hs_first", "hs",
            "stars", "share", "short", "ypa", "lrank_f", "unrated", "nofile", "tpct", "tpct_miss", "transfer", "c3", "c4", "c5",
            "p_drafted_2027", "p_r13_2028", "tier"]   # every model input, for review
    Bd = Bd.sort_values("p_r13_2028", ascending=False)
    Bd[keep + ["player_id"]].round(4).to_csv(os.path.join(OUT, "board_2028_draft.csv"), index=False)
    print(f"\n== 2028 board (the 2026 season, games through {last}; frozen model {M['built_on_commit']}): "
          f"{len(Bd):,} players; tiers {Bd.tier.value_counts().to_dict()}; by position {Bd.groupby('position_group').p_r13_2028.sum().round(1).to_dict()} expected Round 1-3")
    print("   hand read (Fable 10b-2): the top 30, with every class-year reading")
    for r in Bd.head(30).itertuples():
        f_ = lambda v: "-" if pd.isna(v) else str(int(v))
        print(f"   {r.p_r13_2028:5.1%} 2027 {r.p_drafted_2027:5.1%} {r.position_group} {r.player_name} ({r.pos_team}): "
              f"class {f_(r.true_class)}, HS used {f_(r.hs)} (recruit {f_(r.hs_recruit)}, roster {f_(r.hs_roster)}, "
              f"first usage {f_(r.hs_first)}), stars {f_(r.stars)}, tier {r.tier}")

# --- report only (Fable review 10e): on the holdout, does the frozen model also beat production alone and stars
# alone? It can't change anything (the holdout can only veto); it's the first unseen read on whether recruiting adds.
if "--holdout-report" in sys.argv:
    Z = pd.read_csv(os.path.join(OUT, "frozen_holdout_2024.csv"))
    print("\n== holdout report (no decision): the frozen model against production only and stars only, 2024 snapshot")
    for pos, classes in CLS.items():
        te = F[(F.position_group == pos) & (F.season == HOLDOUT)]
        tr = F[(F.position_group == pos) & F.season.isin(SNAP)]
        z = Z[Z.position_group == pos].set_index("player_id").loc[te.player_id]
        yi = np.array([classes.index(v) for v in te.y])
        llf = -np.log(np.clip(z[[f"p_{c}" for c in classes]].values[np.arange(len(te)), yi], 1e-12, None)).mean()
        res = []
        for nm, cols in (("production only", ["share", "short"] + (["ypa"] if pos == "QB" else [])), ("stars only", ["lrank_f", "unrated", "nofile"])):
            Pb = fit_pred(tr, te, cols, classes)
            res.append(f"{nm} {-np.log(Pb[np.arange(len(te)), yi]).mean():.4f}")
        print(f"   {pos}: frozen {llf:.4f}; " + "; ".join(res))

# --- top-end check (Fable review 10e-2): does a 64% mean 64%? Every past player the model put at 50%+ and at 25-50%
# for Rounds 1-3 in D, held out (buffered, 2014-2023) and on the frozen holdout (2024), with how many went, QB split out.
if "--top-end" in sys.argv:
    ACTIVE = ["WR", "RB", "TE", "QB"]
    Hh = run(cur, "buffered")
    Hh["act"] = Hh.y.isin(["r1", "r23"]).astype(int)
    Hh["src"] = "held out 2014-2023"
    Z = pd.read_csv(os.path.join(OUT, "frozen_holdout_2024.csv"))
    te = F[F.season == HOLDOUT][["player_id", "position_group", "y"]]
    Z = Z.merge(te, on=["player_id", "position_group"])
    Z["act"] = Z.y.isin(["r1", "r23"]).astype(int)
    Z["src"] = "frozen holdout 2024"
    nm = F.drop_duplicates("player_id").set_index("player_id").player_name
    A = pd.concat([Hh[["player_id", "season", "position_group", "p_r13", "act", "src", "y"]],
                   Z[["player_id", "season", "position_group", "p_r13", "act", "src", "y"]]])
    A["band"] = pd.cut(A.p_r13, [0.25, 0.5, 1.01], labels=["25-50%", "50%+"], right=False)
    A["grp"] = np.where(A.position_group == "QB", "QB", "WR/RB/TE")
    print("\n== top-end check: P(Rounds 1-3 in D), every past player at 25%+ (held out and the frozen holdout)")
    t = A.dropna(subset=["band"]).groupby(["grp", "band"], observed=True).agg(n=("act", "size"), went=("act", "sum"), mean_p=("p_r13", "mean"))
    t["rate"] = (t.went / t.n).round(3)
    print("   " + t.round(3).to_string().replace("\n", "\n   "))
    print("   every player at 50%+:")
    for r in A[A.band == "50%+"].sort_values("p_r13", ascending=False).itertuples():
        print(f"     {r.season} {r.position_group} {nm.get(r.player_id, r.player_id)}: {r.p_r13:.0%} -> {r.y} ({r.src})")

# --- the page's data file (--export-page): data/prospects-2028.json for prospects.html's 2028 watch list and
# look-back (Fable reviews 10e-10f). WR / RB / TE only: QB stays off the page until after the April forward test.
# Board odds come from the frozen board file; look-back years 2014-2023 are the lab's held-out (replayed) odds, 2024 the
# frozen holdout, 2025 the frozen forward board (results after the April 2027 draft).
if "--export-page" in sys.argv:
    import json, datetime
    M = json.load(open(os.path.join(OUT, "frozen_model.json")))
    Bd = pd.read_csv(os.path.join(OUT, "board_2028_draft.csv"))
    Bd = Bd[Bd.position_group.isin(["WR", "RB", "TE"]) & Bd.tier.isin(["watch", "maybe"])]
    sched = pd.read_csv(os.path.join(CACHE.replace("p28cache", "cfbcache"), "cfb_schedule_2026.csv"), low_memory=False)
    last = (pd.to_datetime(sched[sched.status == "STATUS_FINAL"].game_date, utc=True).max()
            .tz_convert("America/Chicago").date().isoformat())   # the last final game's local date
    i = lambda v: None if pd.isna(v) else int(v)
    board = [dict(n=r.player_name, pos=r.position_group, team=r.pos_team, cls=i(r.true_class), stars=i(r.stars),
                  p27=round(float(r.p_drafted_2027), 3), p28=round(float(r.p_r13_2028), 3), tier=r.tier) for r in Bd.itertuples()]
    ACTIVE = ["WR", "RB", "TE"]
    Hh = run(cur, "buffered")
    nm = F.drop_duplicates("player_id").set_index("player_id")
    pk = D.dropna(subset=["link"]).sort_values("season").drop_duplicates("link").set_index("link")

    def outcome(pid, Dyr):
        if pid not in pk.index:
            return "not drafted"
        y, rd = int(pk.loc[pid, "season"]), int(pk.loc[pid, "round"])
        tag = f"Round {rd}" if rd <= 3 else f"Day 3 (Round {rd})"
        if y == Dyr:
            return f"{tag}, {y}"
        if y < Dyr:
            return f"left a year early: {tag}, {y}"
        return f"returned to school: {tag}, {y}"

    years = []
    def add(df, snap, label, pcol, results=True):
        t = df[(df.season == snap) & df.position_group.isin(["WR", "RB", "TE"])].sort_values(pcol, ascending=False).head(12)
        rows = []
        for r in t.itertuples():
            o = outcome(r.player_id, snap + 2) if results else "results after the April 2027 draft"
            rows.append(dict(n=nm.player_name.get(r.player_id, ""), pos=r.position_group, team=nm.pos_team.get(r.player_id, ""),
                             p=round(float(getattr(r, pcol)), 3), out=o, hit13=results and o.startswith("Round") and int(o.split()[1].rstrip(",")) <= 3))
        years.append(dict(draft=snap + 2, label=label, rows=rows,
                          top12_r13=sum(1 for x in rows if x["hit13"]) if results else None))
    for snap in SNAP:
        add(Hh, snap, "replayed from past data", "p_r13")
    Zh = pd.read_csv(os.path.join(OUT, "frozen_holdout_2024.csv"))
    add(Zh, HOLDOUT, "clean past test, locked before scoring", "p_r13")
    Zf = pd.read_csv(os.path.join(OUT, "frozen_forward_2025.csv"))
    add(Zf, HOLDOUT + 1, "locked ahead of the draft", "p_r13", results=False)
    doc = dict(built=datetime.date.today().isoformat(), model_commit=M["built_on_commit"], data_through=last,
               draft=2028, positions=["WR", "RB", "TE"],
               tiers=dict(watch=0.25, maybe=0.10),
               tested=dict(top=dict(band="50%+", n=30, went=21, predicted=0.64), mid=dict(band="25-50%", n=85, went=33, predicted=0.33),
                           source="every past WR / RB / TE at that level, held out 2014-2023 plus the frozen 2024 holdout"),
               board=board, lookback=years[::-1])
    out = os.path.join(ROOT, "data", "prospects-2028.json")
    json.dump(doc, open(out, "w"), indent=0, ensure_ascii=False)
    print(f"\n== page data: {out}: board {len(board)} (watch {sum(b['tier'] == 'watch' for b in board)}), look-back {len(years)} years; "
          f"data through {last}")
    for y in years:
        print(f"   {y['draft']} {y['label']}: top 12 Round 1-3 {y['top12_r13']}")
