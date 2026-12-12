#!/usr/bin/env python3
"""Lab 43, L1: rookie pick odds (scripts/build_pick_odds.py) graded leaving one draft class out.

Pass rule (lab43_plan_pass_rules.txt, written before this ran):
  KEEP if Brier skill > 0 with the 90% range above zero for Hit and for Starter-or-better in both tables (superflex and
  1QB), AND in no more than 1 of the 8 slot groups does the observed rate fall outside the 90% range of its held-out
  prediction.
Definitions settled before the run (written in the results first):
  * The RB shift (18 picks) is a fixed judgment in build_pick_odds.py, not chosen from the data, so it stays 18. The
    1QB QB shift is re-chosen inside each fold by the script's own rule (about one QB per class in picks 1-12).
  * "90% range of its held-out prediction": the 5th-95th percentile of the group's rate when each held-out player's
    outcome is drawn from his own predicted odds (2,000 draws). The group rule is applied per table and per outcome.
  * Skill range: classes resampled with replacement (2,000), skill = 1 - sum(model Brier) / sum(baseline Brier).
  * Baseline: one rate for every pick, from the same eight training classes.
  * Odds as the site shows them: the smoothed table (pool-adjacent groups), TEs at +0.5 a catch, QBs at 6-point TDs.
Exploratory, not part of the rule: the same scores with the outcome "best season within the first five" (older classes
have had longer windows).

Usage: python3 scripts/backtests/lab43/l1_pick_odds_loco.py RAW_DIR
RAW_DIR holds nflverse draft_picks.csv, games.csv and stats_player_week_YYYY.csv (2015 on), as for build_pick_odds.py.
"""
import sys

import numpy as np
import pandas as pd

RAW = sys.argv[1]
CLASSES = list(range(2015, 2024))
GROUPS = [(1, 4), (5, 8), (9, 12), (13, 18), (19, 24), (25, 36), (37, 48), (49, 9999)]
HIT = {"QB": 20, "WR": 14, "RB": 15, "TE": 12}
START = {"QB": 16, "WR": 12, "RB": 12, "TE": 10}
RB_UP = 18
SHIFTS = [0, 16, 24, 32, 40, 48, 64, 96]
SHIPPED_QB_SHIFT = 40
B = 2000
rng = np.random.default_rng(43)

dp = pd.read_csv(f"{RAW}/draft_picks.csv", low_memory=False)
dp = dp[dp.season.isin(CLASSES) & dp.position.isin(["QB", "RB", "WR", "TE"])].copy()
dp = dp[["season", "pick", "position", "gsis_id"]].rename(columns={"gsis_id": "gid"})

frames = []
for y in range(2015, 2100):
    try:
        w = pd.read_csv(f"{RAW}/stats_player_week_{y}.csv", low_memory=False)
    except FileNotFoundError:
        break
    frames.append(w[w.season_type == "REG"][["player_id", "season", "week", "fantasy_points_ppr", "receptions", "passing_tds"]])
wk = pd.concat(frames, ignore_index=True)
gm = pd.read_csv(f"{RAW}/games.csv", low_memory=False)
gm = gm[gm.game_type == "REG"]
done = [s for s in sorted(wk.season.unique()) if (gm.season == s).any() and gm[gm.season == s].home_score.notna().all()]
wk = wk[wk.season.isin(done)]
ss = wk.assign(tep=lambda x: x.fantasy_points_ppr + 0.5 * x.receptions.fillna(0),
               qb6=lambda x: x.fantasy_points_ppr + 2 * x.passing_tds.fillna(0)).groupby(["player_id", "season"]).agg(
    gp=("week", "count"), ppr=("fantasy_points_ppr", "sum"), tep=("tep", "sum"), qb6=("qb6", "sum")).reset_index()
ss = ss[ss.gp >= 8]
ss["ppg_ppr"], ss["ppg_tep"], ss["ppg_qb6"] = ss.ppr / ss.gp, ss.tep / ss.gp, ss.qb6 / ss.gp


def best(gid, pos, yr, window):
    s = ss[ss.player_id == gid]
    if window:
        s = s[(s.season >= yr) & (s.season < yr + window)]
    col = "ppg_tep" if pos == "TE" else "ppg_qb6" if pos == "QB" else "ppg_ppr"
    return s[col].max() if len(s) else 0.0


def outcomes(window):
    d = dp.copy()
    b = np.array([best(r.gid, r.position, r.season, window) for r in d.itertuples(index=False)])
    b = np.nan_to_num(b)
    d["hit"] = (b >= d.position.map(HIT).values).astype(int)
    d["sob"] = (b >= d.position.map(START).values).astype(int)   # Starter or better
    return d


def order(d, qb_shift):
    d = d.copy()
    d["key"] = d.pick - d.position.eq("RB") * RB_UP + d.position.eq("QB") * qb_shift
    d = d.sort_values(["season", "key", "pick"])
    d["rk"] = d.groupby("season").cumcount() + 1
    d["g"] = np.select([(d.rk >= lo) & (d.rk <= hi) for lo, hi in GROUPS], list(range(len(GROUPS))))
    return d


def pav(n, h):
    blocks = [[[i], n[i], h[i]] for i in range(len(n))]
    i = 0
    while i < len(blocks) - 1:
        a, b = blocks[i], blocks[i + 1]
        if a[1] and b[1] and b[2] / b[1] > a[2] / a[1] + 1e-9:
            blocks[i] = [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
            del blocks[i + 1]
            i = max(i - 1, 0)
        else:
            i += 1
    out = [0.0] * len(n)
    for idx, nn, hh in blocks:
        for j in idx:
            out[j] = round(100 * hh / nn) / 100 if nn else 0.0
    return out


def table(train):
    n = [int((train.g == k).sum()) for k in range(len(GROUPS))]
    e = [int(train[train.g == k].hit.sum()) for k in range(len(GROUPS))]
    s = [int(train[train.g == k].sob.sum()) for k in range(len(GROUPS))]
    sob = pav(n, s)
    hit = [min(a, b) for a, b in zip(pav(n, e), sob)]
    return hit, sob


def qb_shift_for(d, classes):
    best_sh, best_key = None, None
    for sh in SHIFTS:
        if sh == 0:
            continue
        o = order(d[d.season.isin(classes)], sh)
        top12 = (o[(o.position == "QB") & (o.rk <= 12)].shape[0]) / len(classes)
        key = (abs(top12 - 1.0), -sh)
        if best_key is None or key < best_key:
            best_sh, best_key = sh, key
    return best_sh


def run(d, fmt_name):
    rows, shifts = [], []
    for c in CLASSES:
        train_cl = [x for x in CLASSES if x != c]
        sh = 0 if fmt_name == "sf" else qb_shift_for(d, train_cl)
        shifts.append(sh)
        o = order(d, sh)
        tr, te = o[o.season.isin(train_cl)], o[o.season == c].copy()
        hit, sob = table(tr)
        te["p_hit"], te["p_sob"] = [hit[g] for g in te.g], [sob[g] for g in te.g]
        te["b_hit"], te["b_sob"] = tr.hit.mean(), tr.sob.mean()
        rows.append(te)
    return pd.concat(rows), shifts


def brier_parts(r, y):
    m = (r["p_" + y] - r[y]) ** 2
    b = (r["b_" + y] - r[y]) ** 2
    return r.assign(m=m, b=b).groupby("season")[["m", "b"]].sum()


def skill_range(per):
    seasons = per.index.values
    sk = []
    for _ in range(B):
        pick = rng.choice(seasons, len(seasons), replace=True)
        s = per.loc[pick].sum()
        sk.append(1 - s.m / s.b)
    s = per.sum()
    return 1 - s.m / s.b, np.percentile(sk, 5), np.percentile(sk, 95)


def calib(r, y):
    out = []
    for k, (lo, hi) in enumerate(GROUPS):
        g = r[r.g == k]
        p = g["p_" + y].values
        sims = (rng.random((B, len(p))) < p).mean(axis=1)
        lo5, hi95 = np.percentile(sims, 5), np.percentile(sims, 95)
        obs = g[y].mean()
        out.append((lo, hi, len(g), p.mean(), obs, lo5, hi95, not (lo5 - 1e-9 <= obs <= hi95 + 1e-9)))
    return out


def report(window, label):
    d = outcomes(window)
    lines = [f"\n=== {label} ===  ({len(d)} drafted QB/RB/WR/TE, classes 2015-2023, seasons through {max(done)})"]
    verdict = []
    for fmt_name in ("sf", "1qb"):
        r, shifts = run(d, fmt_name)
        if fmt_name == "1qb":
            lines.append(f"1QB shift re-chosen per held-out class: {shifts} (shipped {SHIPPED_QB_SHIFT}; "
                         f"{sum(s != SHIPPED_QB_SHIFT for s in shifts)} of 9 folds differ)")
        for y, yname in (("hit", "Hit"), ("sob", "Starter or better")):
            sk, lo, hi = skill_range(brier_parts(r, y))
            cal = calib(r, y)
            outside = sum(c[-1] for c in cal)
            ok = lo > 0 and outside <= 1
            verdict.append(ok)
            lines.append(f"\n{fmt_name.upper()} {yname}: Brier skill {sk:+.3f} (90% {lo:+.3f} to {hi:+.3f}); "
                         f"groups outside their range: {outside} of 8 -> {'pass' if ok else 'FAIL'}")
            for lo_, hi_, n, pm, obs, l5, h95, bad in cal:
                lines.append(f"  picks {lo_:>2}-{'' if hi_ > 999 else hi_:<3} n={n:<4} said {100*pm:5.1f}%  did {100*obs:5.1f}%  "
                             f"range {100*l5:5.1f}-{100*h95:5.1f}%{'   <- outside' if bad else ''}")
    return lines, all(verdict)


out, keep = report(None, "RULE: best completed season (as the site's table)")
out2, keep2 = report(5, "EXPLORATORY: best season within the first five")
print("\n".join(out))
print(f"\nVERDICT (rule): {'KEEP' if keep else 'see the failing lines'}")
print("\n".join(out2))
print(f"\nexploratory, all four pass: {keep2}")


# ---- Added after the first run (written in the results log before these ran) ----
# The rule's group check is close to automatic under leave-one-class-out: every class puts the same number of players
# in each slot group, so the average held-out prediction for a group equals the pooled rate (rounding and pooling
# aside). Two views that can fail, both exploratory (not part of the verdict):
#  (a) walk-forward: each class 2018-2023 predicted from the classes before it only, outcome = best season in the first
#      three (every class has three completed seasons, so the windows match);
#  (b) class by class: each (class, group) cell's observed rate against its own held-out range; about 10% outside is
#      what chance gives.


def walk_forward(window=3):
    d = outcomes(window)
    lines = [f"\n=== EXPLORATORY (a): walk-forward, best season in the first {window}, classes 2018-2023 ==="]
    for fmt_name in ("sf", "1qb"):
        rows, shifts = [], []
        for c in range(2018, 2024):
            train_cl = [x for x in CLASSES if x < c]
            sh = 0 if fmt_name == "sf" else qb_shift_for(d, train_cl)
            shifts.append(sh)
            o = order(d, sh)
            tr, te = o[o.season.isin(train_cl)], o[o.season == c].copy()
            hit, sob = table(tr)
            te["p_hit"], te["p_sob"] = [hit[g] for g in te.g], [sob[g] for g in te.g]
            te["b_hit"], te["b_sob"] = tr.hit.mean(), tr.sob.mean()
            rows.append(te)
        r = pd.concat(rows)
        if fmt_name == "1qb":
            lines.append(f"1QB shift chosen on earlier classes: {shifts}")
        for y, yname in (("hit", "Hit"), ("sob", "Starter or better")):
            sk, lo, hi = skill_range(brier_parts(r, y))
            cal = calib(r, y)
            lines.append(f"{fmt_name.upper()} {yname}: skill {sk:+.3f} (90% {lo:+.3f} to {hi:+.3f}); groups outside: "
                         f"{sum(c_[-1] for c_ in cal)} of 8; said/did by group: "
                         + ", ".join(f"{100*c_[3]:.0f}/{100*c_[4]:.0f}" for c_ in cal))
    return lines


def class_by_class():
    d = outcomes(None)
    lines = ["\n=== EXPLORATORY (b): each class's groups against their own held-out range (rule outcome) ==="]
    for fmt_name in ("sf", "1qb"):
        r, _ = run(d, fmt_name)
        for y, yname in (("hit", "Hit"), ("sob", "Starter or better")):
            out, tot = 0, 0
            for (c, k), g in r.groupby(["season", "g"]):
                p = g["p_" + y].values
                sims = (rng.random((B, len(p))) < p).mean(axis=1)
                lo5, hi95 = np.percentile(sims, 5), np.percentile(sims, 95)
                obs = g[y].mean()
                tot += 1
                out += not (lo5 - 1e-9 <= obs <= hi95 + 1e-9)
            lines.append(f"{fmt_name.upper()} {yname}: {out} of {tot} class-group cells outside their 90% range "
                         f"({100*out/tot:.0f}%; chance alone gives about 10%, a little less with small groups)")
    return lines


print("\n".join(walk_forward()))
print("\n".join(class_by_class()))
