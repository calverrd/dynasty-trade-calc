#!/usr/bin/env python3
"""Rookie pick odds (Elite / Starter / Bust by rookie-draft slot) for superflex and 1QB leagues.

Usage: python scripts/build_pick_odds.py RAW_DIR OUT_JSON [REPORT_TXT]

RAW_DIR is the folder fetch_nflverse.py fills (draft_picks.csv, stats_player_week_YYYY.csv).

Method (the same as the superflex table that has been on the Trade Chart since November):
  * 2015-2023 NFL draft classes, QB / RB / WR / TE.
  * There is no historical rookie ADP, so each class is put in rookie-draft order by NFL draft slot, with RBs moved
    up 18 picks (fantasy drafts take Round 2 RBs in the 1st).
  * 1QB order: the same, with QBs moved down QB_SHIFT picks. The shift is chosen from the data so that, on average,
    about one QB per class goes in a 12-team rookie 1st round (picks 1-12), which is how 1QB rookie drafts tend to go.
    The report lists the other shifts tried.
  * Outcome = best completed regular season (8+ games): Elite = QB 20+, WR 14+, RB 15+, TE 17+ PPG; Starter = QB 16+,
    others 12+; Bust = neither. PPR scoring (the report also shows TEs with +0.5 per catch).
  * Groups: rookie picks 1-4, 5-8, 9-12, 13-18, 19-24, 25-36, 37-48, 49+ (12-team).
  * "smoothed": if a later group hits (Elite + Starter) more often than an earlier one, the two are pooled so the odds
    never rise later in the draft (the superflex table did this once, for picks 5-8 vs 9-12). Superflex: Elite stays as
    measured unless it would exceed the pooled hit rate. 1QB: Elite is pooled the same way on its own (Starter =
    Hit - Elite), so a later group never shows a higher Elite rate either.

The superflex table is rebuilt too and compared with the one on the site, so the method can be audited.
"""
import json
import sys
from datetime import datetime, timezone

import pandas as pd

RAW, OUT = sys.argv[1], sys.argv[2]
REPORT = sys.argv[3] if len(sys.argv) > 3 else None
CLASSES = range(2015, 2024)
GROUPS = [(1, 4), (5, 8), (9, 12), (13, 18), (19, 24), (25, 36), (37, 48), (49, 9999)]
ELITE = {"QB": 20, "WR": 14, "RB": 15, "TE": 17}
START = {"QB": 16, "WR": 12, "RB": 12, "TE": 12}
QB_START_1QB = 18   # 1QB only: a 16-17 PPG QB is a superflex starter but about a QB2 in a 12-team 1QB league
TE_PREM = True      # TEs scored with +0.5 per catch: this reproduces the superflex table on the site
RB_UP = 18
SHIFTS = [0, 16, 24, 32, 40, 48, 64, 96]
SITE_SF = [[1, 4, 56, 31, 14], [5, 8, 50, 15, 35], [9, 12, 36, 29, 35], [13, 18, 30, 24, 46], [19, 24, 24, 11, 65],
           [25, 36, 10, 13, 77], [37, 48, 6, 6, 88], [49, 9999, 4, 2, 94]]   # the table on the Trade Chart (Nov 2026)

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
    seasons.append(w[["player_id", "season", "week", "fantasy_points_ppr", "receptions"]])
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
ss = wk.assign(tep=lambda x: x.fantasy_points_ppr + 0.5 * x.receptions.fillna(0)).groupby(["player_id", "season"]).agg(
    gp=("week", "count"), ppr=("fantasy_points_ppr", "sum"), tep=("tep", "sum")).reset_index()
ss = ss[ss.gp >= 8]
best_ppr = (ss.ppr / ss.gp).groupby(ss.player_id).max().to_dict()
best_tep = (ss.tep / ss.gp).groupby(ss.player_id).max().to_dict()


def outcome(r, te_prem, one_qb=False):
    b = (best_tep if (te_prem and r.position == "TE") else best_ppr).get(r.gid, 0) or 0
    st = QB_START_1QB if (one_qb and r.position == "QB") else START[r.position]
    return "elite" if b >= ELITE[r.position] else "starter" if b >= st else "bust"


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
        e = (g.out == "elite").sum()
        s = (g.out == "starter").sum()
        out.append({"lo": lo, "hi": hi, "n": int(n), "elite": round(100 * e / n) if n else 0,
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


def smooth(t, elite_too=False):
    """Pool adjacent groups when a later one hits more often. With elite_too (1QB), Elite is pooled the same way on
    its own, so it never rises later in the draft either; Hit and Bust are unchanged and Starter = Hit - Elite."""
    hit = pav(t, lambda r: r["_e"] + r["_s"])
    eli = pav(t, lambda r: r["_e"]) if elite_too else [r["elite"] for r in t]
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
    d1["out"] = [outcome(r, te_prem, one_qb=True) for r in d1.itertuples(index=False)]
    for sh in SHIFTS:
        o = order(d1, sh)
        t2 = table(o)
        res[(sh, te_prem)] = (t2, smooth(t2, elite_too=True), qb_spread(o))
        o16 = order(dd, sh)   # same order with the superflex QB bar, for comparison
        t3 = table(o16)
        res[(sh, te_prem, "qb16")] = (t3, smooth(t3, elite_too=True), qb_spread(o16))

# 1QB shift: about one QB per class in picks 1-12 (closest to 1.0; ties go to the larger shift)
cands = [(abs(res[(sh, TE_PREM)][2][1] - 1.0), -sh, sh) for sh in SHIFTS if sh > 0]
QB_SHIFT = sorted(cands)[0][2]


def fmt(rows):
    return "\n".join(f"  picks {r[0]:>2}-{'' if r[1] > 999 else r[1]:<3} elite {r[2]:>3}%  starter {r[3]:>3}%  bust {r[4]:>3}%  (hit {r[2] + r[3]}%)" for r in rows)


def fmt_raw(t):
    return "\n".join(f"  picks {r['lo']:>2}-{'' if r['hi'] > 999 else r['hi']:<3} n={r['n']:<3} elite {r['elite']:>3}%  starter {r['starter']:>3}%  hit {r['elite'] + r['starter']}%" for r in t)


rep.append("\nSUPERFLEX, as on the site now:\n" + fmt(SITE_SF))
for te_prem in (False, True):
    t, sm, q = res[("sf", te_prem)]
    rep.append(f"\nSUPERFLEX rebuilt here ({'TE +0.5/catch' if te_prem else 'PPR'}), QBs per class in picks 1-4 / 1-12: {q[0]} / {q[1]}\n raw:\n{fmt_raw(t)}\n smoothed:\n{fmt(sm)}")
rep.append("\n1QB: QBs moved down N picks. QBs per class in rookie picks 1-4 / 1-12 for each N:")
for sh in SHIFTS:
    q = res[(sh, TE_PREM)][2]
    rep.append(f"  N={sh:<3} {q[0]:.2f} / {q[1]:.2f}{'   <- used' if sh == QB_SHIFT else ''}")
t, sm, q = res[(QB_SHIFT, TE_PREM)]
rep.append(f"\n1QB (QBs down {QB_SHIFT} picks, {'TE +0.5/catch' if TE_PREM else 'PPR'}, QB Starter {QB_START_1QB}+ PPG):\n raw:\n{fmt_raw(t)}\n smoothed (what the site shows):\n{fmt(sm)}")
t3, sm3, _ = res[(QB_SHIFT, TE_PREM, "qb16")]
rep.append(f"\n1QB with the superflex QB Starter bar (16+), for comparison:\n raw:\n{fmt_raw(t3)}\n smoothed:\n{fmt(sm3)}")

sf_t, sf_sm, sf_q = res[("sf", TE_PREM)]
data = {
    "built": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    "classes": [min(CLASSES), max(CLASSES)], "seasonsThrough": int(max(done)),
    "definitions": {"elite": ELITE, "starter": START, "qbStarter1qb": QB_START_1QB, "minGames": 8,
                    "scoring": "PPR" + (" (TE +0.5/catch)" if TE_PREM else "") + ", best completed regular season",
                    "rbUp": RB_UP, "qbDown1qb": QB_SHIFT},
    "columns": ["lo", "hi", "elite", "starter", "bust"],
    "sf": SITE_SF,
    "oneQb": sm,
    "audit": {"sfRebuiltRaw": sf_t, "sfRebuiltSmoothed": sf_sm, "oneQbRaw": t,
              "qbPerClass": {"sf": {"top4": sf_q[0], "top12": sf_q[1]}, "oneQb": {"top4": q[0], "top12": q[1]}}},
}
for r in data["audit"]["sfRebuiltRaw"] + [x for x in data["audit"]["oneQbRaw"] if x is not None]:
    r.pop("_e", None)
    r.pop("_s", None)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=1)
text = "\n".join(rep)
print(text)
if REPORT:
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write(text + "\n")
