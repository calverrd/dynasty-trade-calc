#!/usr/bin/env python3
"""Kicker dome and wind lab (shadow, Dec 18 2026; PLAN.md in this folder, filed before the run).

Scores the live K projection (scripts/proj/kdst_log.py `ours`, = index.html kProjector) against four variants:
nodome, dome_wf (dome coefficient refit walk-forward), wind_lin and wind15 (live + a walk-forward wind coefficient,
wind as recorded for the game). Roof before kickoff as the site sees it (a retractable roof is blank: N144).
Window: scored 2002-2026 (2026 through Week 14), Weeks 3+, standard kicker scoring; fits use every season from 1999
before the one scored. Bar (Lab F's): MAE range below 0 (week-cluster bootstrap 3,000, 90%, Bonferroni k = 4), better
in 2/3 of seasons, Spearman within week not worse.
usage: python3 -I k_dome_wind.py REPO GAMES_CSV OUT_FILE
"""
import importlib.util, json, os, shutil, sys, tempfile
import numpy as np, pandas as pd

REPO, GAMES, OUT = sys.argv[1:4]
CUR, LAST_WK_CUR, FIRST, FIT0 = 2026, 14, 2002, 1999; NB = 3000; K = 4
WIND_HI = 15   # mph; PLAN.md: a common rule of thumb, no source (NUMBERS row if it ships)
rng = np.random.default_rng(62)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
src = open(os.path.join(REPO, "scripts/proj/kdst_log.py")).read()
a = 'out[t] = [None if k is None else round(k, 2), None if d is None else round(d, 2), ln["src"]]'
assert src.count(a) == 1
src = src.replace(a, a[:-1] + ', sK, 1 if ln["dome"] else 0]')   # the variant copy also returns the scale and the dome flag
td = tempfile.mkdtemp(); open(os.path.join(td, "kl_var.py"), "w").write(src)
def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
KV = load_mod(os.path.join(td, "kl_var.py"), "kl_var"); KL = load_mod(os.path.join(REPO, "scripts/proj/kdst_log.py"), "kl_live")
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats"))
for f in os.listdir(os.path.join(REPO, "data/stats")):
    if f[:4].isdigit(): shutil.copy(os.path.join(REPO, "data/stats", f), os.path.join(tmp, "stats", f))
for m in (KV, KL): m.DATA = tmp
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]

rows, parity_n, parity_bad = [], 0, 0
for y in range(FIT0, CUR + 1):
    gy = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    K_, _ = KL.load_stats(y)
    ak = {}
    for r in K_: ak[(r["w"], r["tm"])] = ak.get((r["w"], r["tm"]), 0.0) + KL.k_points(r)
    weeks = [w for w in sorted({w for (w, _) in ak}) if w >= 3 and (y < CUR or w <= LAST_WK_CUR)]
    # the lines file as the site has it before kickoff: a retractable roof (open / closed) is blank
    gl = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line),
           None if pd.isna(r.total_line) else float(r.total_line), r.roof if r.roof in ("dome", "outdoors") else None, None, None] for r in gy.itertuples()]
    json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": gl}, open(os.path.join(tmp, "lines.json"), "w"))
    wind = {}
    for r in gy.itertuples():
        wv = float(r.wind) if r.roof in ("outdoors", "open") and not pd.isna(r.wind) else (0.0 if r.roof in ("dome", "closed") else np.nan)
        for t in (KL.tk(r.home_team), KL.tk(r.away_team)): wind[(int(r.week), t)] = wv
    for wk in weeks:
        v = KV.ours(y, wk)
        if y % 5 == 0:
            live = KL.ours(y, wk); parity_n += 1; parity_bad += int(any(live[t][0] != v[t][0] for t in live))
        for t, x in v.items():
            if (wk, t) in ak and x[0] is not None:
                rows.append(dict(season=y, week=wk, team=t, actual=ak[(wk, t)], live=x[0], s=x[3], dome=x[4], wind=wind.get((wk, t), np.nan)))
shutil.rmtree(tmp, ignore_errors=True); shutil.rmtree(td, ignore_errors=True)
A = pd.DataFrame(rows)
A["nodome"] = A.live - A.s * 0.573 * A.dome
A["xd"] = A.s * A.dome
A["xw"] = A.s * A.wind.fillna(0.0)                                   # no wind on file: no term (dome / closed: 0 mph)
A["xh"] = A.s * (A.wind >= WIND_HI).astype(float)                    # NaN >= 15 is False: no term
coef = {}
for v, base, x in [("dome_wf", "nodome", "xd"), ("wind_lin", "live", "xw"), ("wind15", "live", "xh")]:
    out = np.full(len(A), np.nan)
    for y in range(FIRST, CUR + 1):
        tr = A[A.season < y]; b = float((tr[x] * (tr.actual - tr[base])).sum() / (tr[x] ** 2).sum())
        coef.setdefault(v, {})[y] = b; m = (A.season == y).values; out[m] = A[base].values[m] + b * A[x].values[m]
    A[v] = out
P = A[A.season >= FIRST].copy()
VAR = ["nodome", "dome_wf", "wind_lin", "wind15"]

say(f"# Kicker dome and wind lab, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md filed first)")
say(f"window: scored {FIRST}-{CUR} ({P.season.nunique()} seasons; {CUR} through Week {LAST_WK_CUR}), Weeks 3+, standard kicker scoring; "
    f"fits walk-forward on {FIT0}+ seasons before the one scored")
say(f"rows: {len(P)} kicker team-weeks; dome credit (fixed dome before kickoff): {int(P.dome.sum())}; outdoor / open with wind on file: "
    f"{int(P.wind.notna().sum() - (P.dome == 1).sum())}; no wind on file: {int(P.wind.isna().sum())}; wind >= {WIND_HI} mph: {int((P.wind >= WIND_HI).sum())}")
say(f"check: variant copy = live kdst_log.py on {parity_n} weeks: {'yes' if parity_bad == 0 else f'NO ({parity_bad})'}")
nw = P[P.wind.isna()]
say(f"check (failure injection: no wind on file): wind term exactly 0 on all {len(nw)} such rows: "
    f"{'yes' if len(nw) and (nw.wind_lin == nw.live).all() and (nw.wind15 == nw.live).all() else 'NO'}")
say("check: non-degenerate, rows moved per variant: " + ", ".join(f"{v} {int((P[v] - P.live).abs().gt(1e-9).sum())}" for v in VAR))
for v in ["dome_wf", "wind_lin", "wind15"]:
    c = coef[v]; say(f"walk-forward coefficient {v}: " + " ".join(f"{y}:{c[y]:+.3f}" for y in (FIRST, 2010, 2016, 2020, 2025, CUR)))
say(f"(live dome coefficient 0.573; dome_wf above is the same quantity refit)")

def spear(df, col):
    return df.groupby(["season", "week"]).apply(lambda g: g[col].corr(g.actual, method="spearman"), include_groups=False).mean()
say("\nMAE and Spearman within week, all rows")
for h in ["live"] + VAR: say(f"  {h:<9} MAE {(P[h] - P.actual).abs().mean():.4f}   rho {spear(P, h):.4f}")
say(f"\nvs live, all rows; 90% week-cluster bootstrap ({NB}), Bonferroni k = {K}; bar: range below 0, better in 2/3 of seasons, rho not worse")
S = sorted(P.season.unique()); need = int(np.ceil(2 * len(S) / 3))
for h in VAR:
    d = (P[h] - P.actual).abs() - (P.live - P.actual).abs()
    W = d.groupby(P.season * 100 + P.week).agg(["sum", "count"]).values; ix = rng.integers(0, len(W), (NB, len(W)))
    bs = W[ix, 0].sum(1) / W[ix, 1].sum(1); a = 0.10 / K; lo, hi = np.percentile(bs, [100 * a / 2, 100 * (1 - a / 2)])
    won = sum(d[P.season == s].mean() < 0 for s in S); drho = spear(P, h) - spear(P, "live")
    ok = hi < 0 and won >= need and drho >= 0
    say(f"  {h:<9} MAE diff {d.mean():+.4f} (boot mean {bs.mean():+.4f}) [{lo:+.4f}, {hi:+.4f}]  better in {won} of {len(S)} (need {need})  "
        f"Spearman {drho:+.4f}  {'PASS' if ok else 'no pass'}")
# the rows each variant is about
dm = P[P.dome == 1]; wh = P[P.wind >= WIND_HI]
say(f"\nsubsets (descriptive): dome rows ({len(dm)}): actual - nodome projection {(dm.actual - dm.nodome).mean():+.3f} pts a game "
    f"(the live term adds {(dm.live - dm.nodome).mean():+.3f}); wind >= {WIND_HI} rows ({len(wh)}): actual - live {(wh.actual - wh.live).mean():+.3f}")
say("\n## Where I'd look hardest for my own error")
say("- Wind is as recorded for the game, not a forecast: an upper bound on what a forecast could add.")
say("- Wind coverage drops in 2022 (51%), 2023 (79%) and 2026 (24%); those games get no wind term, which dilutes wind there.")
say("- Dome credit is the fixed domes only (a retractable roof is blank before kickoff, as on the site); closed retractable games count as no dome.")
say("- The walk-forward fits have no intercept and hold every other coefficient at its live value.")
open(OUT, "w").write("\n".join(lines) + "\n")
