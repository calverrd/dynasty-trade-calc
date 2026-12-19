#!/usr/bin/env python3
"""R5 / R7 / R8 (shadow, Dec 18 2026; PLAN.md in this folder, filed before the run): the Streamers band, the "If he
sits" backup floors and the reason thresholds, replayed on the live blend, 2022-2025, Weeks 3-18.
usage: python3 -I r5_r7_r8.py REPO BASE_PKL RAW_DIR PBP_DIR OUT_FILE
  BASE_PKL  the walk-forward projection dump (lab_variants.py base: player_id, season, week, position, team, ppr, proj)
  RAW_DIR   nflverse stats_<y>.csv, inj_<y>.csv, ep_<y>.csv, games.csv, db_playerids.csv
  PBP_DIR   play_by_play_<y>.csv.gz
"""
import sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

REPO, BASE, RAW, PBP, OUT = sys.argv[1:6]
SEASONS = [2022, 2023, 2024, 2025]; POS = ["QB", "RB", "WR", "TE"]; WK0 = 3
BAND = {"QB": (13, 28), "RB": (25, 45), "WR": (30, 55), "TE": (10, 20)}          # build_streamers.py (N8)
W = {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}                               # the blend's weights
LINE = {"QB": 12, "RB": 24, "WR": 36, "TE": 12}                                  # usable finish
FLOOR = {"QB": 10.0, "RB": 6.0, "WR": 7.0, "TE": 5.0}                             # CONT_FLOOR (N10)
KEY_POS = {"usage_up": {"QB", "WR"}, "matchup": {"QB", "WR"}, "total": {"QB", "WR", "TE"}, "legs": {"QB"}, "i10": {"RB"}}
LIVE_T = {"usage_up": 3, "matchup": 8, "total": 8, "legs": 4, "i10": 3}
NEIGH = {"usage_up": [2, 3, 4, 5], "matchup": [6, 8, 10, 12], "total": [6, 8, 10, 12], "legs": [3, 4, 5, 6], "i10": [2, 3, 4]}
K8 = sum(len(v) - 1 for v in NEIGH.values()); NB = 2000
rng = np.random.default_rng(578)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))

# ---------------------------------------------------------------- inputs
B = pd.read_pickle(BASE); B = B[B.season.isin(SEASONS) & B.position.isin(POS)].copy()
ST = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False) for y in SEASONS]); ST = ST[(ST.season_type == "REG") & ST.position.isin(POS)]
ST["fin"] = ST.groupby(["season", "week", "position"]).fantasy_points_ppr.rank(ascending=False, method="first")
fin = ST.set_index(["season", "week", "player_id"]).fin.to_dict(); played = set(zip(ST.season, ST.week, ST.player_id))
name = dict(zip(ST.player_id, ST.player_display_name))
INJ = pd.concat([pd.read_csv(f"{RAW}/inj_{y}.csv", low_memory=False) for y in SEASONS]); INJ = INJ[(INJ.game_type == "REG") & INJ.position.isin(POS)]
rep = INJ.dropna(subset=["report_status"]).drop_duplicates(["season", "week", "gsis_id"], keep="last").set_index(["season", "week", "gsis_id"]).report_status.to_dict()
EP = pd.concat([pd.read_csv(f"{RAW}/ep_{y}.csv", low_memory=False, usecols=["season", "week", "player_id", "total_fantasy_points_exp"]) for y in SEASONS])
xfp = EP.groupby(["season", "week", "player_id"]).total_fantasy_points_exp.sum().to_dict()
ids = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False)[["gsis_id", "sleeper_id"]].dropna()
ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids = ids.dropna()
s2g = dict(zip(ids.sleeper_id.astype(int).astype(str), ids.gsis_id.astype(str)))
A = pd.concat([pd.read_csv(f"{REPO}/data/archive/sleeper-proj-{y}.csv.gz").assign(season=y) for y in SEASONS]); A = A[A.pos.isin(POS)].copy()
A["player_id"] = A.sleeper_id.astype(str).map(s2g); A = A.dropna(subset=["player_id"]).drop_duplicates(["season", "week", "player_id"])
sl = A.set_index(["season", "week", "player_id"]).pts_ppr.to_dict()
G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[(G.game_type == "REG") & G.season.isin(SEASONS)]
TK = lambda t: {"LA": "LA", "LAR": "LA"}.get(t, t)
opp_of, imp, team_weeks = {}, {}, set()
for r in G.itertuples():
    h, a = TK(r.home_team), TK(r.away_team); opp_of[(r.season, r.week, h)] = a; opp_of[(r.season, r.week, a)] = h
    team_weeks |= {(r.season, r.week, h), (r.season, r.week, a)}
    if pd.notna(r.spread_line) and pd.notna(r.total_line):
        imp[(r.season, r.week, h)] = (r.total_line + r.spread_line) / 2; imp[(r.season, r.week, a)] = (r.total_line - r.spread_line) / 2

# ---------------------------------------------------------------- candidates (as sbt_blend.py)
B["team"] = B.team.map(TK); B["sl"] = [sl.get(k, np.nan) for k in zip(B.season, B.week, B.player_id)]; B["sat"] = False
B["st"] = [rep.get(k, "") for k in zip(B.season, B.week, B.player_id)]
last_ours = {}
for (p, s), d in B.sort_values("week").groupby(["player_id", "season"]):
    last_ours[(p, s)] = list(zip(d.week, d.proj, d.team))
ex = []
for r in A.itertuples():
    k = (r.season, r.week, r.player_id)
    if k in played or rep.get(k, "") in ("Out", "Doubtful") or r.week < WK0: continue
    h = [x for x in last_ours.get((r.player_id, r.season), []) if r.week - 4 <= x[0] < r.week]
    ex.append(dict(player_id=r.player_id, season=r.season, week=r.week, position=r.pos, team=TK(r.team), ppr=0.0,
                   proj=(h[-1][1] if h else np.nan), sl=r.pts_ppr, sat=True, st=rep.get(k, "")))
C = pd.concat([B[["player_id", "season", "week", "position", "team", "ppr", "proj", "sl", "sat", "st"]], pd.DataFrame(ex)], ignore_index=True)
C = C[(C.week >= WK0) & ~C.st.isin(["Out", "Doubtful"])].copy()
w = C.position.map(W)
C["blend"] = np.where(C.proj.notna() & C.sl.notna(), C.sl + w * (C.proj - C.sl), np.where(C.sl.notna(), C.sl, C.proj))
C = C[C.blend.notna()].copy()
C["rk"] = C.groupby(["season", "week", "position"]).blend.rank(ascending=False, method="first")
C["fin"] = [fin.get(k, np.nan) for k in zip(C.season, C.week, C.player_id)]
C["usable"] = (C.fin <= C.position.map(LINE)) & ~C.sat
C["wk"] = C.season * 100 + C.week
C["inband"] = [BAND[p][0] <= r <= BAND[p][1] for p, r in zip(C.position, C.rk)]

# fixtures (PLAN failure injection): blend falls back to ours / Sleeper; neither -> not ranked
fx = pd.DataFrame(dict(proj=[10.0, np.nan, np.nan], sl=[np.nan, 8.0, np.nan]))
fb = np.where(fx.proj.notna() & fx.sl.notna(), 0, np.where(fx.sl.notna(), fx.sl, fx.proj))
assert fb[0] == 10.0 and fb[1] == 8.0 and np.isnan(fb[2])

L = C[C.inband].copy()
say(f"# R5 / R7 / R8, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md filed first)")
say(f"window: {SEASONS[0]}-{SEASONS[-1]} ({len(SEASONS)} seasons), Weeks {WK0}-18; candidates {len(C)} ({int(C.sat.sum())} Sleeper-projected with no stat line, counted 0); "
    f"listed (live band) {len(L)}")
say(f"check (replication): live band usable {100 * L.usable.mean():.1f}% here vs 33.3% in Dec 10's lab (sbt_blend_out.txt): "
    f"{'within 2 points' if abs(100 * L.usable.mean() - 33.3) <= 2 else 'MORE than 2 points apart'}; by position " +
    ", ".join(f"{p} {100 * L[L.position == p].usable.mean():.1f}%" for p in POS))

# ---------------------------------------------------------------- R5
say("\n## R5: the band (report only; the top end can't be tested, PLAN.md)")
third = {}
for p in POS:
    lo, hi = BAND[p]; d = C[C.position == p]
    sl5 = [(a, a + 4) for a in range(max(1, lo - 10), hi + 11, 5)]
    say(f"{p} band {lo}-{hi}: usable by 5-rank slice: " + "  ".join(f"{a}-{b}{'*' if lo <= a and b <= hi else ''} {100 * d[d.rk.between(a, b)].usable.mean():.0f}%" for a, b in sl5) + "   (* inside the band)")
    t = np.array_split(np.arange(lo, hi + 1), 3); third[p] = d[d.rk.isin(t[-1])].usable.mean()
    say(f"   bottom third of the band ({t[-1][0]}-{t[-1][-1]}): {100 * third[p]:.1f}% (R7's bar)")
    inside_lo, outside_lo = d[d.rk.between(lo, lo + 4)].usable.mean(), d[d.rk.between(lo - 5, lo - 1)].usable.mean()
    inside_hi, outside_hi = d[d.rk.between(hi - 4, hi)].usable.mean(), d[d.rk.between(hi + 1, hi + 5)].usable.mean()
    say(f"   ends: top 5 inside {100 * inside_lo:.0f}% / 5 above {100 * outside_lo:.0f}%; bottom 5 inside {100 * inside_hi:.0f}% / 5 below {100 * outside_hi:.0f}%"
        + ("  NOTE: the 5 below are as usable as the 5 inside" if outside_hi >= inside_hi else ""))
    wd = hi - lo + 1; rows = []
    for dl in (-round(0.25 * wd), 0, round(0.25 * wd)):
        for dh in (-round(0.25 * wd), 0, round(0.25 * wd)):
            a, b = max(1, lo + dl), hi + dh; x = d[d.rk.between(a, b)]
            rows.append(f"{a}-{b}: {len(x) / d.wk.nunique():.1f} a week, {100 * x.usable.mean():.1f}%")
    say("   ends moved by -25% / 0 / +25% of the width: " + " | ".join(rows))

# ---------------------------------------------------------------- R8 inputs
ST["xfp"] = [xfp.get(k, np.nan) for k in zip(ST.season, ST.week, ST.player_id)]
ST["qr"] = ST.rushing_yards.fillna(0) * 0.1 + ST.rushing_tds.fillna(0) * 6
H = ST.sort_values(["player_id", "season", "week"])
g = H.groupby(["player_id", "season"])
H["x3"] = g.xfp.transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean()); H["xse"] = g.xfp.transform(lambda s: s.shift(1).expanding().mean())
H["gp"] = g.cumcount(); H["qrs"] = g.qr.transform(lambda s: s.shift(1).expanding().mean())
hist = {k: v for k, v in zip(zip(H.season, H.week, H.player_id), zip(H.x3, H.xse, H.gp, H.qrs))}
def prior(s, wk, pid):   # for a player without a stat line this week: his values going into it
    d = H[(H.player_id == pid) & (H.season == s) & (H.week < wk)]
    if not len(d): return (np.nan, np.nan, 0, np.nan)
    return (d.xfp.tail(3).mean(), d.xfp.mean(), len(d), d.qr.mean())
vals = [hist.get(k) or prior(*k) for k in zip(L.season, L.week, L.player_id)]
L["x3"], L["xse"], L["gp"], L["qrs"] = zip(*vals)
L["opp"] = [opp_of.get((s, wk, t)) for s, wk, t in zip(L.season, L.week, L.team)]
al = ST.groupby(["season", "position", "opponent_team", "week"]).fantasy_points_ppr.sum().reset_index(); mu = {}
for (s, p), a in al.groupby(["season", "position"]):
    for wk in range(2, 19):
        m = a[a.week < wk].groupby("opponent_team").fantasy_points_ppr.mean()
        if len(m):
            r = m.rank(ascending=False, method="first")
            for t in m.index: mu[(s, p, TK(t), wk)] = r[t]
ir = pd.Series(imp).rename("imp").reset_index(); ir.columns = ["season", "week", "team", "imp"]
ir["rk"] = ir.groupby(["season", "week"]).imp.rank(ascending=False, method="first"); irk = ir.set_index(["season", "week", "team"]).rk.to_dict()
L["mu"] = [mu.get((s, p, o, wk), 99) for s, p, o, wk in zip(L.season, L.position, L.opp, L.week)]
L["irk"] = [irk.get((s, wk, t), 99) for s, wk, t in zip(L.season, L.week, L.team)]
use = ["season", "season_type", "week", "posteam", "play_type", "yardline_100", "rusher_player_id", "qb_kneel", "qb_scramble", "two_point_attempt"]
posmap = ST.drop_duplicates("player_id").set_index("player_id").position; i10c = {}
for y in SEASONS:
    q = pd.read_csv(f"{PBP}/play_by_play_{y}.csv.gz", usecols=use, low_memory=False)
    q = q[(q.season_type == "REG") & q.posteam.notna() & (q.two_point_attempt != 1) & (q.play_type == "run") & q.rusher_player_id.notna()
          & (q.qb_kneel != 1) & (q.qb_scramble != 1) & (q.yardline_100 <= 10)]
    q = q[q.rusher_player_id.map(posmap) == "RB"]
    for wk in range(2, 19):
        rec = q[(q.week < wk) & (q.week >= wk - 3)].groupby("rusher_player_id").size().rename("r").to_frame(); rec["s"] = q[q.week < wk].groupby("rusher_player_id").size()
        for pid, r in rec.sort_values(["r", "s"], ascending=False).head(15).r.items(): i10c[(y, wk, pid)] = r
L["i10n"] = [i10c.get((s, wk, p), 0) for s, wk, p in zip(L.season, L.week, L.player_id)]
TAG = {"usage_up": lambda d, t: (d.gp >= 5) & (d.x3 - d.xse >= t), "matchup": lambda d, t: d.mu <= t, "total": lambda d, t: d.irk <= t,
       "legs": lambda d, t: d.qrs >= t, "i10": lambda d, t: d.i10n >= t}
L["exp"] = np.nan
for p in POS:
    m = LogisticRegression(C=1e6, max_iter=1000).fit(L.loc[L.position == p, ["blend"]], L.loc[L.position == p, "usable"])
    L.loc[L.position == p, "exp"] = m.predict_proba(L.loc[L.position == p, ["blend"]])[:, 1]
L["res"] = L.usable.astype(float) - L.exp
WKS = sorted(L.wk.unique()); IX = rng.integers(0, len(WKS), (NB, len(WKS)))

def gain_draws(base, tag):
    a = base[tag].groupby(base.wk[tag]).agg(["sum", "count"]).reindex(WKS).fillna(0) if tag.any() else None
    ra = base.res[tag].groupby(base.wk[tag]).agg(["sum", "count"]).reindex(WKS).fillna(0)
    rb = base.res[~tag].groupby(base.wk[~tag]).agg(["sum", "count"]).reindex(WKS).fillna(0)
    return ra["sum"].values[IX].sum(1) / np.maximum(1, ra["count"].values[IX].sum(1)) - rb["sum"].values[IX].sum(1) / np.maximum(1, rb["count"].values[IX].sum(1))

say(f"\n## R8: reason thresholds (gain = usable rate with minus without, beyond the blend; 90% week bootstrap; neighbour vs live, Bonferroni k = {K8})")
r8_change = []
for k, ts in NEIGH.items():
    base = L[L.position.isin(KEY_POS[k])].copy()
    tags = {t: TAG[k](base, t).values for t in ts}
    live = tags[LIVE_T[k]]; gl = gain_draws(base.reset_index(drop=True), pd.Series(live))
    say(f"{k} ({'/'.join(sorted(KEY_POS[k]))}; {len(base)} listed):")
    for t in ts:
        tg = pd.Series(tags[t]); b0 = base.reset_index(drop=True)
        g_ = gain_draws(b0, tg); full = b0.res[tg].mean() - b0.res[~tg].mean()
        moved = int((tags[t] != live).sum())
        line = f"   {t:>3}{' (live)' if t == LIVE_T[k] else ''}: tagged {int(tg.sum()):5d}, usable {100 * b0.usable[tg].mean():5.1f}%, gain {100 * full:+5.1f} [{100 * np.percentile(g_, 5):+.1f}, {100 * np.percentile(g_, 95):+.1f}]"
        if t != LIVE_T[k] and moved == 0:   # non-degenerate rule (CLAUDE.md rule 4): a variant that changes no one fails, said plainly
            say(line + "  DEGENERATE: changes no listed player (fails as a variant)"); continue
        if t != LIVE_T[k]:
            dd = g_ - gl; a = 0.10 / K8; lo, hi = np.percentile(dd, [100 * a / 2, 100 * (1 - a / 2)])
            won = sum((b0.res[tg & (b0.season == s)].mean() - b0.res[~tg & (b0.season == s)].mean()) > (b0.res[pd.Series(live) & (b0.season == s)].mean() - b0.res[~pd.Series(live) & (b0.season == s)].mean()) for s in SEASONS)
            ok = lo > 0 and won >= 3 and tg.sum() >= 100
            line += f"  vs live {100 * dd.mean():+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}], ahead in {won} of 4, {moved} players change  {'PASS' if ok else ''}"
            if ok: r8_change.append((k, t))
        say(line)
say("R8 result: " + (", ".join(f"{k} -> {t}" for k, t in r8_change) if r8_change else "every live threshold stays (no neighbour clears the bar)"))

# ---------------------------------------------------------------- R7: backups behind a starter on the report
say("\n## R7: backup floors (pairs as the Dec 10 lab; graded where the starter sat)")
Ck = C[["season", "week", "player_id", "position", "team", "blend", "ppr", "usable", "sat"]]
xf = {k: v for k, v in xfp.items()}
rows = []
for (s, t, p), h in Ck.groupby(["season", "team", "position"]):
    for wk in sorted(h.week.unique()):
        prev = h[(h.week < wk) & (h.week >= wk - 4)]
        if not len(prev): continue
        depth = prev.sort_values("week").groupby("player_id").tail(1).sort_values("blend", ascending=False)
        nst = 3 if p == "WR" else 1; starters, bench = depth.head(nst), depth.iloc[nst:]
        cur = h[h.week == wk].set_index("player_id")
        for sp in starters.itertuples():
            stt = rep.get((s, wk, sp.player_id), "")
            if stt not in ("Questionable", "Doubtful", "Out"): continue
            bk = next((b for b in bench.itertuples() if rep.get((s, wk, b.player_id), "") not in ("Out", "Doubtful")), None)
            if bk is None: continue
            swk = {x for x in range(1, wk) if (s, x, sp.player_id) in played}
            bw = [x for x in range(1, wk) if (s, x, bk.player_id) in played and x not in swk]
            xs_ = [xf.get((s, x, bk.player_id)) for x in bw]; xs_ = [v for v in xs_ if v is not None and v == v]
            if bk.player_id in cur.index:
                bp, ba, us = float(cur.loc[bk.player_id, "blend"]), float(cur.loc[bk.player_id, "ppr"]), bool(cur.loc[bk.player_id, "usable"])
            elif (s, wk, bk.player_id) in played or (s, wk, t) not in team_weeks: continue
            else: bp, ba, us = float(bk.blend), 0.0, False
            rows.append(dict(season=s, week=wk, wk=s * 100 + wk, pos=p, st=stt, sat=(s, wk, sp.player_id) not in played, pred=bp, ppr=ba, usable=us,
                             n_wo=len(bw), xfp_wo=(np.mean(xs_) if xs_ else np.nan)))
P_ = pd.DataFrame(rows)
qp = P_[(P_.st == "Questionable") & ~P_.sat]
say(f"pairs {len(P_)}; starter sat in {100 * P_.sat.mean():.0f}% (failure injection: {len(qp)} Questionable starters who played are left out of the graded set below)")
S_ = P_[P_.sat]
assert not (S_.st.eq("Questionable") & ~S_.sat).any()
grid = {"QB": [6, 8, 10, 12, 14], "RB": [4, 5, 6, 7, 8, 9, 10], "WR": [5, 6, 7, 8, 9], "TE": [3, 4, 5, 6, 7]}
r7_change = []
for p in POS:
    d = S_[S_.pos == p]; bar = third[p]
    say(f"{p}: {len(d)} backups with the starter out; bar = the band's bottom third {100 * bar:.1f}%; live floor {FLOOR[p]:g}")
    fl = grid[p]
    for a, b in zip([-1e9] + fl, fl + [1e9]):
        x = d[(d.pred >= a) & (d.pred < b)]
        lab = f"under {b:g}" if a < -1e8 else f"{a:g}+" if b > 1e8 else f"{a:g}-{b:g}"
        if not len(x): say(f"   projected {lab}: none"); continue
        note = ""
        if len(x) >= 30 and a >= -1e8:
            note = "  at or above the bar" if x.usable.mean() >= bar else "  BELOW the bar"
        say(f"   projected {lab}: n {len(x):4d}, usable {100 * x.usable.mean():5.1f}%{note}")
    # the rule (PLAN): the slice just below the live floor joins if it clears the bar on 30+; the slice just above leaves if it fails on 30+
    steps = sorted(set(fl) | {FLOOR[p]}); i = steps.index(FLOOR[p])
    below = d[(d.pred >= steps[i - 1]) & (d.pred < FLOOR[p])] if i > 0 else d.iloc[0:0]
    above = d[(d.pred >= FLOOR[p]) & (d.pred < steps[i + 1])] if i + 1 < len(steps) else d.iloc[0:0]
    # every slice, step by step from the live floor (PLAN: "a slice below that rate on 30+ cases moves the floor above it")
    new = FLOOR[p]
    for j in range(i, len(steps) - 1):   # upward: slices from the floor that fail push it up, until one doesn't
        x = d[(d.pred >= steps[j]) & (d.pred < steps[j + 1])]
        if len(x) >= 30 and x.usable.mean() < bar: new = steps[j + 1]
        else: break
    if new == FLOOR[p]:
        for j in range(i - 1, -1, -1):   # downward: slices below that clear the bar on 30+ join
            x = d[(d.pred >= steps[j]) & (d.pred < steps[j + 1])]
            if len(x) >= 30 and x.usable.mean() >= bar: new = steps[j]
            else: break
    if new != FLOOR[p]:
        x = d[(d.pred >= min(new, FLOOR[p])) & (d.pred < max(new, FLOOR[p]))]
        se = np.sqrt(max(x.usable.mean() * (1 - x.usable.mean()), 1e-9) / len(x))
        r7_change.append((p, f"{FLOOR[p]:g} -> {new:g} (the {min(new, FLOOR[p]):g}-{max(new, FLOOR[p]):g} slice: {100 * x.usable.mean():.1f}% on {len(x)}, "
                             f"bar {100 * bar:.1f}%, binomial SE {100 * se:.1f} points)"))
    for mult in (1.25, 1.5, 2.0):
        for n in (1, 2, 3):
            extra = d[(d.pred < FLOOR[p]) & (d.n_wo >= n) & (d.xfp_wo >= mult * FLOOR[p])]
            if mult == 1.5 or n == 2:
                say(f"   history clause {mult}x, {n}+ games: adds {len(extra):3d} below the floor, usable {100 * extra.usable.mean() if len(extra) else float('nan'):5.1f}%{' (live)' if (mult, n) == (1.5, 2) else ''}")
say("R7 result by the filed rule: " + ("; ".join(f"{p} {c}" for p, c in r7_change) if r7_change else "every live floor stays"))

say("\n## Where I'd look hardest for my own error")
say("- Ours is today's walk-forward recipe (trained from 2013), not Dec 10's lab file; the replication line says how close the band came.")
say("- Sleeper's archived number already knew Sunday's inactives (Dec 10 lab, section 0), so the blend here is a best case next to a midweek list.")
say("- R7's depth chart is built from projections (as the Dec 10 lab), not the live page's depth file; the next man up can differ.")
say("- R8's gains are among listed players only; a looser threshold also tags more players, so the gain can fall while the count rises.")
open(OUT, "w").write("\n".join(lines) + "\n")
