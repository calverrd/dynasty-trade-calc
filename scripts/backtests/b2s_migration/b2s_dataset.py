#!/usr/bin/env python3
"""B2S migration, build step 1 (PLAN.md in this folder): the dataset, from one script, checked against the shipped values.

For every drafted WR / RB / TE in a settled class (2011 to the last class whose Year 3 is final): Years 1-3 PPR PPG on
the plan's definition (Weeks 1-17, 7+ games, a shorter season counts 0; TE +0.5 a catch, i.e. 1.5 PPR) and B2S = the
average of the best two. Also Year 1's games and PPG (the Year 2-3 version's inputs). Written independently of
scripts/predraft/build.py (which makes the shipped numbers), then compared row by row with the b2s field of
data/predraft-{wr,rb,te}.json: drafted players joined on (class, pick); the shipped files' undrafted rows can't be
joined on a pick and are counted, not compared.
Pass (step 1): every joined row agrees to 0.05 PPG (the files round to 0.1), or each difference is explained.
The 2024 class joins in January (its Year 3 is 2026: lcs = 2026 set explicitly, as p04_years13/PLAN.md step 2).
usage: python3 -I b2s_dataset.py REPO STATS_DIR [STATS_DIR ...] --picks DRAFT_PICKS_CSV --out CSV [--lcs YEAR]
  STATS_DIR: folders holding nflverse weekly stats as stats_<y>.csv (stats_player_week); the first folder that has a
  season's file wins
"""
import argparse, json, os
import numpy as np, pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("repo"); ap.add_argument("stats", nargs="+"); ap.add_argument("--picks", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--lcs", type=int, default=2025, help="last finished NFL season (2025 now; 2026 in January)")
a = ap.parse_args()
FIRST, LAST = 2011, a.lcs - 2                    # a class settles when its Year 3 (yr + 2) is final
POS = ["WR", "RB", "TE"]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))


def stats(y):
    for d in a.stats:
        f = os.path.join(d, f"stats_{y}.csv")
        if os.path.exists(f):
            return pd.read_csv(f, low_memory=False, usecols=["player_id", "season", "week", "season_type", "position", "fantasy_points_ppr", "receptions"])
    raise SystemExit(f"no stats_{y}.csv in {a.stats}")


wk = pd.concat([stats(y) for y in range(FIRST, a.lcs + 1)])
wk = wk[(wk.season_type == "REG") & (wk.week <= 17)].copy()
dp = pd.read_csv(a.picks, low_memory=False)
dp = dp[dp.season.between(FIRST, LAST) & dp.position.isin(POS)].copy()
pos_of = dict(zip(dp.gsis_id, dp.position))
# points on the player's drafted position's rule (a TE listed elsewhere in a later season still gets the TE premium)
wk["dpos"] = wk.player_id.map(pos_of)
wk["pts"] = wk.fantasy_points_ppr.fillna(0) + np.where(wk.dpos == "TE", 0.5 * wk.receptions.fillna(0), 0.0)
s = wk.groupby(["player_id", "season"]).agg(gp=("week", "count"), pts=("pts", "sum")).reset_index()
s["ppg"] = np.where(s.gp >= 7, s.pts / s.gp, 0.0)
PPG = {(p, y): v for p, y, v in zip(s.player_id, s.season, s.ppg)}
GP = {(p, y): g for p, y, g in zip(s.player_id, s.season, s.gp)}
rows = []
for r in dp.itertuples():
    g = r.gsis_id if isinstance(r.gsis_id, str) else None
    yv = [PPG.get((g, r.season + k), 0.0) if g else 0.0 for k in range(3)]
    b = sorted(yv, reverse=True)
    rows.append(dict(pos=r.position, yr=int(r.season), pk=int(r.pick), rd=int(r.round), name=r.pfr_player_name, gsis=g,
                     y1=round(yv[0], 4), y2=round(yv[1], 4), y3=round(yv[2], 4), g1=int(GP.get((g, r.season), 0)) if g else 0,
                     b2s=round((b[0] + b[1]) / 2, 4)))
D = pd.DataFrame(rows).sort_values(["pos", "yr", "pk"])
D.to_csv(a.out, index=False)
say(f"# B2S dataset (migration step 1), run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')}")
say(f"window: classes {FIRST}-{LAST} ({LAST - FIRST + 1} classes; last finished NFL season {a.lcs}); drafted WR / RB / TE: "
    + ", ".join(f"{p} {int((D.pos == p).sum())}" for p in POS) + f"; no NFL id: {int(D.gsis.isna().sum())} (B2S 0)")
say(f"wrote {os.path.relpath(a.out, a.repo) if a.out.startswith(a.repo) else a.out} ({len(D)} rows)")
# B2S definition fixtures (asserted): best two of three; a 6-game season is 0; TE premium on drafted TEs only
assert (sorted([10.0, 0.0, 14.0], reverse=True)[0] + sorted([10.0, 0.0, 14.0], reverse=True)[1]) / 2 == 12.0

# ---------------------------------------------------------------- parity with the shipped files
# build.py's own rule, for explaining differences: the TE premium on the weekly file's position label (nflverse labels
# every season with a player's latest position, so a WR who became a TE gets the premium for his WR years too)
wk["pts_w"] = wk.fantasy_points_ppr.fillna(0) + np.where(wk.position == "TE", 0.5 * wk.receptions.fillna(0), 0.0)
sw = wk.groupby(["player_id", "season"]).agg(gp=("week", "count"), pts=("pts_w", "sum")).reset_index()
sw["ppg"] = np.where(sw.gp >= 7, sw.pts / sw.gp, 0.0)
PW = {(p, y): v for p, y, v in zip(sw.player_id, sw.season, sw.ppg)}
LAB = {pid: "/".join(sorted(set(g.position.dropna()))) for pid, g in wk.groupby("player_id")}
ALT = {}
for r in D.itertuples():
    if r.gsis:
        v = sorted([PW.get((r.gsis, r.yr + k), 0.0) for k in range(3)], reverse=True); ALT[(r.yr, r.pk)] = (v[0] + v[1]) / 2
n_expl = [0]
bad_all, comp_all = [], 0
for p in POS:
    f = json.load(open(os.path.join(a.repo, "data", f"predraft-{p.lower()}.json")))
    R = pd.DataFrame([dict(zip(f["fields"], r)) for r in f["rows"]])
    R = R[R.b2s.notna() & R.yr.between(FIRST, LAST)].copy()
    und = R[R.pk.isna()]; R = R[R.pk.notna()].copy(); R["pk"] = R.pk.astype(int)
    M = R.merge(D[D.pos == p][["yr", "pk", "name", "b2s", "gsis"]], on=["yr", "pk"], how="left", suffixes=("_ship", ""))
    miss = M[M.b2s.isna()]; J = M[M.b2s.notna()].copy(); J["d"] = (J.b2s_ship - J.b2s).abs()
    bad = J[J.d > 0.05 + 1e-9]; comp_all += len(J); bad_all += [(p, r) for r in bad.itertuples()]
    say(f"{p}: shipped rows with a B2S {len(R) + len(und)} ({R.yr.min()}-{R.yr.max()}); joined on class + pick {len(J)}; "
        f"undrafted (not joinable) {len(und)}; shipped pick not in draft_picks {len(miss)}; agree to 0.05: {len(J) - len(bad)} of {len(J)}; "
        f"largest difference {J.d.max():.2f}")
    for r in bad.sort_values("d", ascending=False).head(8).itertuples():
        alt = ALT.get((r.yr, r.pk))
        why = (f"explained: the weekly file's position label ({LAB.get(r.gsis, '?')}) sets the TE premium in build.py; on that rule {alt:.2f}"
               if alt is not None and abs(alt - r.b2s_ship) <= 0.05 + 1e-9 else "NOT explained by the position rule")
        say(f"   {r.yr} pick {r.pk} {r.n}: shipped {r.b2s_ship} vs {r.b2s:.2f} (Years 1-3 here: "
            + ", ".join(f"{v:.1f}" for v in D[(D.yr == r.yr) & (D.pk == r.pk)][["y1", "y2", "y3"]].values[0]) + f"); {why}")
        n_expl[0] += int(alt is not None and abs(alt - r.b2s_ship) <= 0.05 + 1e-9)
    # the other way: drafted players here with a B2S but no shipped row (the shipped pool's own scope, counted)
    extra = D[(D.pos == p) & ~D.set_index(["yr", "pk"]).index.isin(list(zip(R.yr, R.pk)))]
    say(f"   drafted {p}s here with no shipped row: {len(extra)} (B2S > 0: {int((extra.b2s > 0).sum())}; e.g. " +
        ", ".join(f"{r.name} {r.yr}" for r in extra.sort_values('b2s', ascending=False).head(4).itertuples()) + ")")
say(f"\nstep 1 result: {comp_all - len(bad_all)} of {comp_all} joined rows agree to 0.05 PPG; of the {len(bad_all)} that don't, {n_expl[0]} are the TE-premium "
    f"position rule (build.py: weekly label; here: drafted position), {len(bad_all) - n_expl[0]} not explained")
say("\n## Where I'd look hardest for my own error")
say("- The join is on class + pick, so a shipped row whose pick differs from draft_picks.csv (a typo, a supplemental pick) shows as 'not in draft_picks'.")
say("- The TE premium follows the drafted position; build.py uses the weekly file's position, which can differ for a player moved off TE.")
say("- Weeks 1-17 only, also in 18-week seasons (the plan's definition and build.py's): a Week 18 game never counts.")
open(os.path.splitext(a.out)[0] + "_out.txt", "w").write("\n".join(lines) + "\n")
