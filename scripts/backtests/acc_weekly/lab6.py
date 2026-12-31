"""J100 part 6: the low and high ends the page shows for kickers and defenses. How often is the real score below, inside, above? PLAN.md.

python3 lab6.py --build  the live kdst_log.py's projections for every team-week, saved; --dry [seed]  real scores dealt out inside each season; --plant  scores drawn from the page's own band; no flag: the run"""
import json
import os
import sys
import textwrap
import types

import numpy as np
import pandas as pd

from common import RAW, SEASONS, TMP, Log, by_season, live, stamp

DRY, PLANT, BUILD = "--dry" in sys.argv, "--plant" in sys.argv, "--build" in sys.argv
rng = np.random.default_rng(int(sys.argv[2]) if DRY and len(sys.argv) > 2 else 5)
F, DATA, STATS = f"{TMP}/lab6.pkl", f"{TMP}/kd", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "stats")
FIRST, BAR, QS, K = 2014, (.17, .23), [.2, .5, .8], 2      # first season scored (three to learn from, 2011 on); the site's own bar for a tail (ranges.py); the ends; looks
A = .05 / K


def build():
    src = live("scripts/proj/kdst_log.py"); KL = types.ModuleType("kdst_live"); os.makedirs(DATA, exist_ok=True); old = sys.argv; sys.argv = ["x", RAW, DATA]; exec(compile(src, "kdst_log.py", "exec"), KL.__dict__); sys.argv = old
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.season.isin(SEASONS)]; rows = []; nn = lambda v, f: None if pd.isna(v) else f(v)
    for y in SEASONS:
        d = json.load(open(f"{STATS}/{y}.json")); C, X = d["k_cols"], d["def"]["cols"]
        full = ([dict(zip(C, r)) for r in d["k"]], [dict(zip(X, r)) for r in d["def"]["rows"]])
        for r in full[0] + full[1]: r["tm"], r["opp"] = KL.tk(r["tm"]), KL.tk(r["opp"])
        gy = g[g.season == y].sort_values(["week", "gameday", "gametime"]); ak, ad = {}, {(r["w"], r["tm"]): KL.def_points(r) for r in full[1]}
        for r in full[0]: ak[(r["w"], r["tm"])] = ak.get((r["w"], r["tm"]), 0.) + KL.k_points(r)
        for w in range(3, int(gy.week.max()) + 1):
            KL.load_stats = lambda s, with_players=False: tuple([r for r in q if r["w"] < w] for q in full)      # nothing from week w on
            ln = [[int(r.week), r.home_team, r.away_team, nn(r.spread_line, float) if r.week <= w else None, nn(r.total_line, float) if r.week <= w else None, r.roof if isinstance(r.roof, str) else None, None, None] for r in gy.itertuples()]
            json.dump(dict(season=y, g=ln), open(f"{DATA}/lines.json", "w"))
            for t, o in KL.ours(y, w).items():
                rows.append((y, w, t, o[0], ak.get((w, t)), o[1], ad.get((w, t))))
        print(y, len(rows), flush=True)
    pd.DataFrame(rows, columns="yr w tm pk ak pd ad".split()).to_pickle(F)


if BUILD:
    build(); sys.exit()
say = Log("lab6.txt", DRY or PLANT)
D = pd.read_pickle(F); s = live("scripts/proj/ranges.py"); a = s.index("    k = np.array(pk, dtype=float)"); fitted = {}
exec("def constants(pk, pd_):\n" + s[a:s.index("    return out", s.index("def kdst_constants"))] + "    return out\n", dict(np=np, QS=QS), fitted)      # ranges.py's own lines for the two bands
SHIP = json.loads(live("data/proj.json"))["r_info"]["kdst"]
R = {"K": D[D.pk.notna() & D.ak.notna() & (D.pk > 0)].rename(columns=dict(pk="p", ak="y"))[["yr", "w", "tm", "p", "y"]].reset_index(drop=True), "DST": D[D.pd.notna() & D.ad.notna()].rename(columns=dict(pd="p", ad="y"))[["yr", "w", "tm", "p", "y"]].reset_index(drop=True)}
ends = {"K": lambda p, q: np.maximum(0, np.outer(p, q)), "DST": lambda p, q: p.values[:, None] + np.sqrt(np.maximum(p.values, 0) + 1)[:, None] * np.array(q)}   # index.html projRangeQ (isKP) and dstRangeQ
if DRY or PLANT:
    for k, d in R.items():
        d["y"] = d.groupby("yr").y.transform(lambda v: v.values[rng.permutation(len(v))])
        if PLANT:
            u = rng.random(len(d)); e = ends[k](d.p, SHIP[k]["q"]); d["y"] = np.where(u < .2, e[:, 0] - 1, np.where(u < .5, (e[:, 0] + e[:, 1]) / 2, np.where(u < .8, (e[:, 1] + e[:, 2]) / 2, e[:, 2] + 1)))
pin = lambda y, e: np.mean([np.where(y >= e[:, i], q * (y - e[:, i]), (1 - q) * (e[:, i] - y)) for i, q in enumerate(QS)], axis=0)
say("J100 part 6. Kicker and defense ranges: Floor (P20) and Ceiling (P80), '1 in 5 weeks below', '1 in 5 weeks above'.", stamp(), "| DRY" if DRY else "| PLANTED" if PLANT else "")
say(f"Standard scoring, Weeks 3 on, {FIRST}-{max(SEASONS)} ({max(SEASONS) - FIRST + 1} seasons), the band learned on 2011 to the season before; the live formulas for the projection and the band. {K} looks, ranges {100 * (1 - A):.1f}%.")
for k, d in R.items():
    e, c = np.full((len(d), 3), np.nan), np.full((len(d), 3), np.nan)
    for S in range(FIRST, max(SEASONS) + 1):
        tr, te = d[d.yr < S], (d.yr == S).values; q = fitted["constants"](*((list(zip(tr.p, tr.y, tr.yr)), []) if k == "K" else ([(1., 1., 0)], list(zip(tr.p, tr.y, tr.yr)))))[k]["q"]
        e[te], c[te] = ends[k](d.p[te], q), np.quantile(tr.y, QS)
    m = (d.yr >= FIRST).values; t, E, Cn, S_ = d[m], e[m], c[m], ends[k](d.p, SHIP[k]["q"])[m]; y = t.y.values
    lo, hi = (y < E[:, 0]).mean(), (y > E[:, 2]).mean(); fine = lambda v: "right" if BAR[0] <= v <= BAR[1] else "WRONG"
    name = {"K": "KICKERS", "DST": "DEFENSES"}[k]
    say(f"\n{name}: {len(t)} team-weeks; projections {t.p.quantile(.1):.1f} to {t.p.quantile(.9):.1f} (middle 80%), real scores {np.quantile(y, .1):.0f} to {np.quantile(y, .9):.0f}; the usual range shown {E[:, 0].mean():.1f} to {E[:, 2].mean():.1f}")
    say(f"  below the low end {lo:.1%} ({fine(lo)}), inside {1 - lo - hi:.1%}, above the high end {hi:.1%} ({fine(hi)}); bar {BAR[0]:.0%}-{BAR[1]:.0%} an end, 60% inside")
    b, a_ = t.assign(b=y < E[:, 0]).groupby("yr").b.mean(), t.assign(b=y > E[:, 2]).groupby("yr").b.mean(); say(f"  by season: below {b.min():.0%} to {b.max():.0%}, above {a_.min():.0%} to {a_.max():.0%}")
    say(f"  with the page's shipped numbers {SHIP[k]['q']} (they have seen these seasons): below {(y < S_[:, 0]).mean():.1%}, above {(y > S_[:, 2]).mean():.1%}")
    th = pd.qcut(t.p.rank(method="first"), 3, labels=["low", "middle", "high"]); say("  by projection: " + "; ".join(f"{g} third (proj {t.p[th == g].mean():.1f}): below {(y < E[:, 0])[th == g].mean():.0%}, above {(y > E[:, 2])[th == g].mean():.0%}" for g in ("low", "middle", "high")))
    r = by_season(t.yr, 100 * (pin(y, Cn) - pin(y, E)) / pin(y, Cn).mean(), a=A); ok = "PASSES" if r["lo"] > 0 and r["up"] >= .75 * r["n"] else "THE WRONG WAY" if r["hi"] < 0 else "not shown"
    say(f"  against one range for everybody (the same low, middle and high for all {name.lower()}): error lower by {r['m']:+.2f}% [{r['lo']:+.2f}, {r['hi']:+.2f}], {r['up']} of {r['n']} seasons  => {ok}")
    g = np.linspace(t.p.min(), t.p.max(), 400); z = ends[k](pd.Series(g), SHIP[k]["q"]); say(f"  the low and the high end always put two {name.lower()} in the same order as Proj: {bool((np.diff(z[:, 0]) >= 0).all() and (np.diff(z[:, 2]) >= 0).all())}")
