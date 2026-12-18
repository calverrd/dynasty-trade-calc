#!/usr/bin/env python3
"""Roof lab (shadow, Dec 18 2026; owner's question on Jason Sanders): what should the K model assume for an upcoming
game under a retractable roof?

The K model (kdst_log.ours, index.html kProjector) adds s x 0.573 for a dome, where dome = the lines file's roof is
"dome" or "closed". nflverse fills "open" / "closed" only after a game is played, so for an upcoming game at a
retractable roof (ARI, ATL, DAL, HOU, IND) the roof is blank and the bonus is 0, while the 0.573 was fit on past
games that carried their real roof. Variants, all with the live model otherwise unchanged:
  unknown  a retractable roof counts as no dome (what the site does today for every upcoming game)
  share    the stadium's closed share in its earlier seasons (walk-forward: games with a known open / closed roof,
           seasons before the one scored; all retractable stadiums pooled when it has none) x the bonus
  closed   always closed
  oracle   the roof as played ( what earlier backtests used; reported, not a candidate)
Scored: every kicker team-week in data/stats, Weeks 3+, 2002-2026 (2026 through Week 14), standard scoring; the rows
that differ (games at a retractable roof) and all rows. Bar (Lab F's): MAE range (week-cluster bootstrap, 3,000, 90%,
Bonferroni k = 2) below 0 on all rows vs unknown, better in two-thirds of seasons, Spearman within week not worse.
Checks: unknown on fixed-dome / outdoor games equals actual (the variants move only retractable games); the variant
copy of kdst_log with a 0 / 1 roof equals the live file.
usage: python3 -I lab_roof.py REPO GAMES_CSV OUT_FILE
"""
import importlib.util, json, os, shutil, sys, tempfile
import numpy as np, pandas as pd

REPO, GAMES, OUT = sys.argv[1:4]
CUR, LAST_WK_CUR, FIRST = 2026, 14, 2002; NB = 3000; K = 2
rng = np.random.default_rng(61)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
src = open(os.path.join(REPO, "scripts/proj/kdst_log.py")).read()
pat = [('dome=a[5] in ("dome", "closed")', 'dome=(float(a[5]) if isinstance(a[5], (int, float)) and not isinstance(a[5], bool) else (1.0 if a[5] in ("dome", "closed") else 0.0))'),
       ('0.573 * (1 if ln["dome"] else 0)', '0.573 * ln["dome"]')]
for a, b in pat:
    assert src.count(a) == 1, a; src = src.replace(a, b)
td = tempfile.mkdtemp(); open(os.path.join(td, "kl_roof.py"), "w").write(src)
def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
KV = load_mod(os.path.join(td, "kl_roof.py"), "kl_roof"); KL = load_mod(os.path.join(REPO, "scripts/proj/kdst_log.py"), "kl_live")
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats"))
for f in os.listdir(os.path.join(REPO, "data/stats")):
    if f[:4].isdigit(): shutil.copy(os.path.join(REPO, "data/stats", f), os.path.join(tmp, "stats", f))
for m in (KV, KL): m.DATA = tmp
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]
RET = G[G.roof.isin(["open", "closed"])]
def share_before(team, y):
    h = RET[(RET.season < y) & (RET.home_team == team)]
    if len(h): return float((h.roof == "closed").mean()), len(h)
    a = RET[RET.season < y]; return (float((a.roof == "closed").mean()) if len(a) else 0.5), 0

def roof_of(r, how, y):
    v = r.roof if isinstance(r.roof, str) else None
    if v not in ("open", "closed") or how == "actual": return v
    if how == "unknown": return None
    if how == "closed": return "closed"
    return share_before(r.home_team, y)[0]

rows, parity_bad, parity_n = [], 0, 0
VAR = ["unknown", "share", "closed", "actual"]
for y in range(1999, CUR + 1):
    gy = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    ret_games = {(int(r.week), KL.tk(r.home_team)) for r in gy.itertuples() if r.roof in ("open", "closed")}
    K_, _ = KL.load_stats(y)
    ak = {}
    for r in K_: ak[(r["w"], r["tm"])] = ak.get((r["w"], r["tm"]), 0.0) + KL.k_points(r)
    weeks = sorted({w for (w, _) in ak}); weeks = [w for w in weeks if w >= 3 and (y < CUR or w <= LAST_WK_CUR)]
    res = {}
    for how in VAR:
        gl = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line),
               None if pd.isna(r.total_line) else float(r.total_line), roof_of(r, how, y), None, None] for r in gy.itertuples()]
        json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": gl}, open(os.path.join(tmp, "lines.json"), "w"))
        res[how] = {wk: KV.ours(y, wk) for wk in weeks}
        if how == "actual" and y % 5 == 0:   # parity: the variant copy with a 0 / 1 roof = the live file
            for wk in weeks: parity_n += 1; parity_bad += int(KL.ours(y, wk) != res[how][wk])
    opp = {(int(r.week), KL.tk(r.away_team)): KL.tk(r.home_team) for r in gy.itertuples()} | {(int(r.week), KL.tk(r.home_team)): KL.tk(r.home_team) for r in gy.itertuples()}
    for wk in weeks:
        for t, v in res["unknown"][wk].items():
            if (wk, t) in ak and v[0] is not None:
                rows.append(dict(season=y, week=wk, team=t, pts=ak[(wk, t)], ret=(wk, opp.get((wk, t))) in ret_games,
                                 **{h: res[h][wk][t][0] for h in VAR}))
shutil.rmtree(tmp, ignore_errors=True); shutil.rmtree(td, ignore_errors=True)
P = pd.DataFrame(rows).rename(columns={"actual": "oracle"}).rename(columns={"pts": "actual"}); P = P[P.season >= FIRST]
VAR = ["unknown", "share", "closed", "oracle"]
say(f"# Roof lab: K projection at retractable roofs, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"rows: {len(P)} kicker team-weeks {FIRST}-{CUR} (Weeks 3+; {CUR} through Week {LAST_WK_CUR}); at a retractable roof: {int(P.ret.sum())}")
say(f"check: variant copy with a 0 / 1 roof = live kdst_log.py on {parity_n} weeks: {'yes' if parity_bad == 0 else f'NO ({parity_bad})'}")
fixed = P[~P.ret]; same = all((fixed[h] == fixed["oracle"]).all() for h in VAR)
say(f"check: games not at a retractable roof identical in every variant: {'yes' if same else 'NO'}")
moved = (P[P.ret].share - P[P.ret].unknown).abs().max(); say(f"check: non-degenerate, largest share - unknown move {moved:.2f}")
sh = {t: share_before(t, CUR) for t in sorted(RET.home_team.unique())}
say("closed share going into 2026 (games with a known roof, all earlier seasons): " + ", ".join(f"{t} {s:.0%} of {n}" for t, (s, n) in sh.items() if n))

def spear(df, col):
    return df.groupby(["season", "week"]).apply(lambda g: g[col].corr(g.actual, method="spearman"), include_groups=False).mean()
say("\nMAE (all rows / retractable rows), Spearman within week (all rows)")
for h in VAR:
    say(f"  {h:<8} {(P[h] - P.actual).abs().mean():.4f} / {(P[P.ret][h] - P[P.ret].actual).abs().mean():.4f}   rho {spear(P, h):.4f}")
say(f"\nvs unknown (today's site), all rows; Bonferroni k = {K} (share, closed); oracle (the roof as played) shown for reference")
for h in ["share", "closed", "oracle"]:
    d = (P[h] - P.actual).abs() - (P.unknown - P.actual).abs()
    W = d.groupby(P.season * 100 + P.week).agg(["sum", "count"]).values; ix = rng.integers(0, len(W), (NB, len(W)))
    bs = W[ix, 0].sum(1) / W[ix, 1].sum(1); a = 0.10 / K; lo, hi = np.percentile(bs, [100 * a / 2, 100 * (1 - a / 2)])
    S = sorted(P.season.unique()); won = sum(d[P.season == s].mean() < 0 for s in S)
    drho = spear(P, h) - spear(P, "unknown")
    ok = hi < 0 and won >= int(np.ceil(2 * len(S) / 3)) and drho >= 0
    say(f"  {h:<8} MAE diff {d.mean():+.4f} (boot mean {bs.mean():+.4f}) [{lo:+.4f}, {hi:+.4f}]  better in {won} of {len(S)} seasons  "
        f"Spearman {drho:+.4f}  {'' if h == 'oracle' else ('PASS' if ok else 'no pass')}")
say("\n## Where I'd look hardest for my own error")
say("- Retractable = a home team with any open / closed game in games.csv; a stadium's first seasons borrow the pooled share.")
say("- The share uses seasons before the one scored, not earlier weeks of the same season (a team's in-season habit is left out).")
say("- 'oracle' knows the roof after the fact; it shows the most a perfect roof call could gain, not something the site can do.")
open(OUT, "w").write("\n".join(lines) + "\n")
