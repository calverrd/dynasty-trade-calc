#!/usr/bin/env python3
"""Rookie pick odds (Hit / Starter / Bust by rookie-draft slot) for superflex and 1QB leagues.

Usage: python scripts/build_pick_odds.py RAW_DIR OUT_JSON [REPORT_TXT] [--two [--last-class Y]]

--two (Dec 30 2026, for the switch to 2.0; the site and the workflow don't use it yet): the same table on Prospects 2.0's own label, so a
pick and a prospect mean the same thing by a hit. Classes 2011 on (N236, R75) through the last one whose first three seasons are all
finished (this settles NOTES F7: every class gets the same three years); --last-class Y stops earlier (the class of 2024 stays shut until the January exam: 2023
is the default, and a later one has to be named). Outcome = the average of a man's best two of Years 1-3, Weeks 1-17, a season under 7
games counting as 0; a quarterback's single best of them, 8+ games. Hit = QB 20+, WR 14+, RB 14+, TE 12+ (2.0's marks); Starter only = QB 16+,
WR 12+, RB 12+, TE 10+ (2.0's second marks). The order of the picks, the groups and the pooling are the same as without it.

RAW_DIR is the folder fetch_nflverse.py fills (draft_picks.csv, stats_player_week_YYYY.csv).

Method (the same as the superflex table that has been on the Trade Chart since November):
  * 2015-2023 NFL draft classes, QB / RB / WR / TE.
  * There is no historical rookie ADP, so each class is put in rookie-draft order by NFL draft slot, with RBs moved
    up 18 picks (fantasy drafts take Round 2 RBs in the 1st).
  * 1QB order: the same, with QBs moved down QB_SHIFT picks. The shift is chosen from the data so that, on average,
    about one QB per class goes in a 12-team rookie 1st round (picks 1-12), which is how 1QB rookie drafts tend to go.
    The report lists the other shifts tried.
  * Outcome = best completed regular season (8+ games), on the site's own marks (Dec 11 2026, patch 113; Fable R31-01):
    Hit = QB 20+, WR 14+, RB 15+, TE 12+ PPG; Starter only = QB 16+, WR / RB 12+, TE 10+ (short of Hit); Bust =
    neither. QB Starter is 16+ in both formats (the owner, Dec 10; the 1QB table used 18+ before). Scoring as everywhere else on the site: PPR, TEs +0.5 per catch, QBs 6 points a passing TD. Until Dec 11
    the table used its own marks (its "Elite" was TE 17+ and QBs at 4-point TDs; its Starter was TE 12+), so its "elite"
    was the site's Hit only for WRs and RBs; that version is kept in the audit block (sfNov2026).
  * Best completed season means older classes have had more seasons (2015: up to eleven; 2023: three). Fable's check
    (brief 31): the table reads close to "within about five seasons", not a Years 1-3 number.
  * Groups: rookie picks 1-4, 5-8, 9-12, 13-18, 19-24, 25-36, 37-48, 49+ (12-team).
  * "smoothed": if a later group reaches Starter or better (Hit + Starter) more often than an earlier one, the two are
    pooled so the odds never rise later in the draft. Hit is pooled the same way on its own (Starter = Starter or
    better - Hit), so a later group never shows a higher Hit rate either (both tables, since Dec 11; before, the
    superflex Hit rate was left as measured).

Both tables are written to OUT_JSON ("sf", "oneQb"); the page reads them (before Dec 11 the superflex table was a
hard-coded copy in index.html).
"""
import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import model_facts   # noqa: E402  (the marks, from model-facts.js: set "one", or 2.0's "two" with --two)

_a = sys.argv[1:]
TWO = "--two" in _a
LAST_CLASS = 2023      # --two: the newest class counted; 2024's results stay shut until the January exam opens them once (prospects_v3)
if "--last-class" in _a:
    _i = _a.index("--last-class"); LAST_CLASS = int(_a[_i + 1]); del _a[_i:_i + 2]
_a = [x for x in _a if x != "--two"]
RAW, OUT = _a[0], _a[1]
REPORT = _a[2] if len(_a) > 2 else None
# classes (NUMBERS.md N69: the first class becomes 2011 at the January rebuild, the owner's floor, Dec 28 2026, R75; the last class is still open, F7), marks (N70: TE Starter 10 no source, R38), RB shift and groups (N71, R39)
CLASSES = range(2011, LAST_CLASS + 1) if TWO else range(2015, 2024)
GROUPS = [(1, 4), (5, 8), (9, 12), (13, 18), (19, 24), (25, 36), (37, 48), (49, 9999)]
SET = "two" if TWO else "one"
ORDER = ("QB", "WR", "RB", "TE")      # as the file has always listed them
HIT = {p: model_facts.marks(SET, "pick", "hit")[p] for p in ORDER}      # the site's Hit marks (TEs at 1.5 a catch, QBs at 6-point TDs)
START = {p: model_facts.marks(SET, "pick", "starter")[p] for p in ORDER}    # the site's Starter marks
# --two: Prospects 2.0's marks (backs 14 with two seasons averaged: owner, Dec 28 2026); its second marks are START's
TE_PREM = True      # TEs scored with +0.5 per catch, as the site's TE marks are
RB_UP = 18
SHIFTS = [0, 16, 24, 32, 40, 48, 64, 96]
SF_NOV = [[1, 4, 56, 31, 14], [5, 8, 50, 15, 35], [9, 12, 36, 29, 35], [13, 18, 30, 24, 46], [19, 24, 24, 11, 65],
          [25, 36, 10, 13, 77], [37, 48, 6, 6, 88], [49, 9999, 4, 2, 94]]   # the Nov 2026 table on its old marks (audit only)

dp = pd.read_csv(f"{RAW}/draft_picks.csv", low_memory=False)
dp = dp[dp.season.isin(CLASSES) & dp.position.isin(["QB", "RB", "WR", "TE"])].copy()
id_col = "gsis_id" if "gsis_id" in dp.columns else "player_id"
dp = dp[["season", "pick", "position", id_col] + [c for c in ("pfr_player_name", "player_name") if c in dp.columns]]
dp = dp.rename(columns={id_col: "gid"})
name_col = "pfr_player_name" if "pfr_player_name" in dp.columns else ("player_name" if "player_name" in dp.columns else None)

last = max(CLASSES) + 2
seasons = []
y = min(CLASSES)
while True:
    try:
        w = pd.read_csv(f"{RAW}/stats_player_week_{y}.csv", low_memory=False)
    except FileNotFoundError:
        break
    w = w[w.season_type == "REG"]
    seasons.append(w[["player_id", "season", "week", "fantasy_points_ppr", "receptions", "passing_tds"]])
    last = y
    y += 1
wk = pd.concat(seasons, ignore_index=True)
# completed seasons only (the newest file may be the season in progress)
done = sorted(wk.season.unique())
cur = max(done)
try:   # finished = every regular-season game has a score (18-week seasons have a Week 18)
    gm = pd.read_csv(f"{RAW}/games.csv", low_memory=False)
    gm = gm[gm.game_type == "REG"]
    if not (gm[gm.season == cur].home_score.notna().all() and (gm.season == cur).any()):
        done = [s for s in done if s != cur]
except FileNotFoundError:
    if wk[wk.season == cur].week.max() < 17:
        done = [s for s in done if s != cur]
wk = wk[wk.season.isin(done)]
if TWO and max(CLASSES) + 2 > max(done):
    sys.exit(f"the class of {max(CLASSES)} hasn't finished three seasons (finished through {max(done)})")
ss = wk.assign(tep=lambda x: x.fantasy_points_ppr + 0.5 * x.receptions.fillna(0),
               qb6=lambda x: x.fantasy_points_ppr + 2 * x.passing_tds.fillna(0)).groupby(["player_id", "season"]).agg(
    gp=("week", "count"), ppr=("fantasy_points_ppr", "sum"), tep=("tep", "sum"), qb6=("qb6", "sum")).reset_index()
ss = ss[ss.gp >= 8]
best_ppr = (ss.ppr / ss.gp).groupby(ss.player_id).max().to_dict()
best_tep = (ss.tep / ss.gp).groupby(ss.player_id).max().to_dict()
best_qb6 = (ss.qb6 / ss.gp).groupby(ss.player_id).max().to_dict()


# --two: each man's average of his best two of Years 1-3 (a quarterback: his best one), as prospects_v3 counts them
w17 = wk[wk.week <= 17].assign(tep=lambda x: x.fantasy_points_ppr + 0.5 * x.receptions.fillna(0)).groupby(["player_id", "season"]).agg(
    gp=("week", "nunique"), ppr=("fantasy_points_ppr", "sum"), tep=("tep", "sum")).reset_index()
B17 = {c: (w17[c] / w17.gp).where(w17.gp >= 7, 0.0).groupby([w17.player_id, w17.season]).first().to_dict() for c in ("ppr", "tep")}
QBS = (ss.qb6 / ss.gp).groupby([ss.player_id, ss.season]).first().to_dict()


def two_years(r, te_prem):
    src = QBS if r.position == "QB" else B17["tep" if te_prem and r.position == "TE" else "ppr"]
    v = sorted((src.get((r.gid, r.season + i), 0.0) for i in range(3)), reverse=True)
    return v[0] if r.position == "QB" else (v[0] + v[1]) / 2


def outcome(r, te_prem):
    if TWO:
        b = two_years(r, te_prem)
        return "hit" if b >= HIT[r.position] else "starter" if b >= START[r.position] else "bust"
    src = best_tep if (te_prem and r.position == "TE") else best_qb6 if r.position == "QB" else best_ppr
    b = src.get(r.gid, 0) or 0
    st = START[r.position]   # one site-wide Starter mark (QB 16+ in 1QB too, the owner Dec 10)
    return "hit" if b >= HIT[r.position] else "starter" if b >= st else "bust"


def order(df, qb_shift):
    d = df.copy()
    d["key"] = d.pick - d.position.eq("RB") * RB_UP + d.position.eq("QB") * qb_shift
    d = d.sort_values(["season", "key", "pick"])
    d["rk"] = d.groupby("season").cumcount() + 1
    return d


def table(d):
    out = []
    for lo, hi in GROUPS:
        g = d[(d.rk >= lo) & (d.rk <= hi)]
        n = len(g)
        e = (g.out == "hit").sum()
        s = (g.out == "starter").sum()
        out.append({"lo": lo, "hi": hi, "n": int(n), "hit": round(100 * e / n) if n else 0,
                    "starter": round(100 * s / n) if n else 0, "_e": int(e), "_s": int(s)})
    return out


def pav(t, key):
    """Pool-adjacent-violators: pooled rate per group (in %), so a later group never beats an earlier one on t[i][key]."""
    blocks = [{"idx": [i], "n": r["n"], "h": key(r)} for i, r in enumerate(t)]
    i = 0
    while i < len(blocks) - 1:
        a, b = blocks[i], blocks[i + 1]
        if a["n"] and b["n"] and b["h"] / b["n"] > a["h"] / a["n"] + 1e-9:
            blocks[i] = {"idx": a["idx"] + b["idx"], "n": a["n"] + b["n"], "h": a["h"] + b["h"]}
            del blocks[i + 1]
            i = max(i - 1, 0)
        else:
            i += 1
    out = [0] * len(t)
    for bl in blocks:
        for j in bl["idx"]:
            out[j] = round(100 * bl["h"] / bl["n"]) if bl["n"] else 0
    return out


def smooth(t, elite_too=True):
    """Pool adjacent groups when a later one reaches Starter or better more often. Hit is pooled the same way on its
    own (elite_too, now the default for both tables), so it never rises later in the draft either; Starter or better
    and Bust are unchanged and Starter = Starter or better - Hit."""
    hit = pav(t, lambda r: r["_e"] + r["_s"])
    eli = pav(t, lambda r: r["_e"]) if elite_too else [r["hit"] for r in t]
    res = []
    for r, h, e in zip(t, hit, eli):
        e = min(e, h)
        res.append([r["lo"], r["hi"], e, h - e, 100 - h])
    return res


def qb_spread(d):
    per = d[d.position == "QB"].groupby("season").rk.apply(list)
    top4 = sum(sum(1 for x in v if x <= 4) for v in per) / len(CLASSES)
    top12 = sum(sum(1 for x in v if x <= 12) for v in per) / len(CLASSES)
    return round(top4, 2), round(top12, 2)


rep = [f"Rookie pick odds, built {datetime.now(timezone.utc):%Y-%m-%d}. Classes {min(CLASSES)}-{max(CLASSES)}, "
       f"outcomes from completed seasons through {max(done)}. {len(dp)} drafted QB/RB/WR/TE."]
res = {}
for te_prem in (False, True):
    dd = dp.copy()
    dd["out"] = [outcome(r, te_prem) for r in dd.itertuples(index=False)]
    sf = order(dd, 0)
    t = table(sf)
    res[("sf", te_prem)] = (t, smooth(t), qb_spread(sf))
    d1 = dp.copy()
    d1["out"] = [outcome(r, te_prem) for r in d1.itertuples(index=False)]
    for sh in SHIFTS:
        o = order(d1, sh)
        t2 = table(o)
        res[(sh, te_prem)] = (t2, smooth(t2, elite_too=True), qb_spread(o))

# 1QB shift: about one QB per class in picks 1-12 (closest to 1.0; ties go to the larger shift)
cands = [(abs(res[(sh, TE_PREM)][2][1] - 1.0), -sh, sh) for sh in SHIFTS if sh > 0]
QB_SHIFT = sorted(cands)[0][2]


def fmt(rows):
    return "\n".join(f"  picks {r[0]:>2}-{'' if r[1] > 999 else r[1]:<3} hit {r[2]:>3}%  starter only {r[3]:>3}%  bust {r[4]:>3}%" for r in rows)


def fmt_raw(t):
    return "\n".join(f"  picks {r['lo']:>2}-{'' if r['hi'] > 999 else r['hi']:<3} n={r['n']:<3} hit {r['hit']:>3}%  starter only {r['starter']:>3}%  bust {100 - r['hit'] - r['starter']}%" for r in t)


rep.append("\nSUPERFLEX, the Nov 2026 table on its old marks (Elite = TE 17+, QBs at 4-point TDs; for comparison):\n" + fmt(SF_NOV))
for te_prem in (False, True):
    t, sm, q = res[("sf", te_prem)]
    rep.append(f"\nSUPERFLEX rebuilt here ({'TE +0.5/catch' if te_prem else 'PPR'}), QBs per class in picks 1-4 / 1-12: {q[0]} / {q[1]}\n raw:\n{fmt_raw(t)}\n smoothed:\n{fmt(sm)}")
rep.append("\n1QB: QBs moved down N picks. QBs per class in rookie picks 1-4 / 1-12 for each N:")
for sh in SHIFTS:
    q = res[(sh, TE_PREM)][2]
    rep.append(f"  N={sh:<3} {q[0]:.2f} / {q[1]:.2f}{'   <- used' if sh == QB_SHIFT else ''}")
t, sm, q = res[(QB_SHIFT, TE_PREM)]
rep.append(f"\n1QB (QBs down {QB_SHIFT} picks, {'TE +0.5/catch' if TE_PREM else 'PPR'}, QB Starter 16+ PPG):\n raw:\n{fmt_raw(t)}\n smoothed (what the site shows):\n{fmt(sm)}")

sf_t, sf_sm, sf_q = res[("sf", TE_PREM)]
data = {
    "built": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    "classes": [min(CLASSES), max(CLASSES)], "seasonsThrough": int(max(done)),
    "definitions": {"hit": HIT, "starter": START, "minGames": {"QB": 8, "WR": 7, "RB": 7, "TE": 7} if TWO else 8,
                    "scoring": "PPR" + (" (TE +0.5/catch)" if TE_PREM else "") + ", QBs 6 points a passing TD, " + ("best two of Years 1-3 averaged (QBs their best one)" if TWO else "best completed regular season"),
                    "rbUp": RB_UP, "qbDown1qb": QB_SHIFT},
    "columns": ["lo", "hi", "hit", "starter", "bust"],
    "sf": sf_sm,
    "oneQb": sm,
    "audit": {"sfRaw": sf_t, "oneQbRaw": t, "sfNov2026": SF_NOV,
              "qbPerClass": {"sf": {"top4": sf_q[0], "top12": sf_q[1]}, "oneQb": {"top4": q[0], "top12": q[1]}}},
}
for r in data["audit"]["sfRaw"] + [x for x in data["audit"]["oneQbRaw"] if x is not None]:
    r.pop("_e", None)
    r.pop("_s", None)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=1)
text = "\n".join(rep)
print(text)
if REPORT:
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write(text + "\n")
