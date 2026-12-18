#!/usr/bin/env python3
"""Lab F (PLAN.md; shadow): the K / D/ST early-season prior. kdst_labf.ours(prior_w=(w, w)) (a shadow copy of kdst_log.py) shrinks each team toward
w x its own last-season rate (re-centred on this season's league average) + (1 - w) x this season's league average for
Weeks 3-8; w = 0 is the live model. w is picked walk-forward: each test season uses the w with the lowest Weeks 3-8 MAE
on every earlier season from 2000. Scored 2002-2026 (2026 through Week 14), K and D/ST separately, standard scoring.
Checks (rule 4): the shadow copy's default (kdst_labf.py) is identical to the live kdst_log.py; Weeks 9+ identical to base;
a team with no last season gets exactly the base number; non-degenerate (some Weeks 3-8 number moves > 0.1).
usage: python3 -I lab_f.py REPO GAMES_CSV OUT_FILE
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd

REPO, GAMES, OUT = sys.argv[1:4]
GRID = [0.0, 0.25, 0.5, 0.75, 1.0]; PICK = GRID[1:]; WEEKS = (3, 8); NB = 3000; FIRST_SCORE = 2002; LAST_WK_CUR = 14; CUR = 2026
rng = np.random.default_rng(53)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
# the variant lives in a shadow copy (kdst_labf.py: the live file + prior_w); the live file is the parity reference
KL = load_mod(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kdst_labf.py"), "kl")
KO = load_mod(os.path.join(REPO, "scripts/proj/kdst_log.py"), "kl_live")
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]

tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats"))
for m in (KL, KO): m.DATA = tmp
cache = {}
for m in (KL, KO):
    ld = m.load_stats
    m.load_stats = (lambda ld: lambda y, with_players=False: cache.setdefault((id(ld), y, with_players), ld(y, with_players)))(ld)
pcache = {}; prv = KL.prev_rates; KL.prev_rates = lambda y: pcache.setdefault(y, prv(y))
for f in os.listdir(os.path.join(REPO, "data/stats")):
    if f[:4].isdigit(): shutil.copy(os.path.join(REPO, "data/stats", f), os.path.join(tmp, "stats", f))
rows, parity_bad, parity_n = [], 0, 0
for y in range(1999, CUR + 1):
    gy = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    gl = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line),
           None if pd.isna(r.total_line) else float(r.total_line), r.roof if isinstance(r.roof, str) else None,
           None if pd.isna(r.home_score) else int(r.home_score), None if pd.isna(r.away_score) else int(r.away_score)] for r in gy.itertuples()]
    json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": gl}, open(os.path.join(tmp, "lines.json"), "w"))
    K, D = KL.load_stats(y)
    ak = {}
    for r in K: ak[(r["w"], r["tm"])] = ak.get((r["w"], r["tm"]), 0.0) + KL.k_points(r)
    ad = {(r["w"], r["tm"]): KL.def_points(r) for r in D}
    weeks = sorted({w for (w, _) in ak} | {w for (w, _) in ad})
    if y == CUR: weeks = [w for w in weeks if w <= LAST_WK_CUR]
    for wk in weeks:
        if wk < 3: continue
        base = KL.ours(y, wk)
        if y % 4 == 0:   # parity with the pre-change file on every 4th season (all weeks)
            old = KO.ours(y, wk); parity_n += 1; parity_bad += int(old != base)
        var = {w: (KL.ours(y, wk, prior_w=(w, w)) if w else base) for w in GRID}
        for t in base:
            for pos, i, act in (("K", 0, ak), ("DST", 1, ad)):
                if (wk, t) in act and base[t][i] is not None:
                    rows.append(dict(season=y, week=wk, team=t, pos=pos, actual=act[(wk, t)], **{f"w{w}": var[w][t][i] for w in GRID}))
shutil.rmtree(tmp, ignore_errors=True)
P = pd.DataFrame(rows); early = P.week.between(*WEEKS)
say(f"# Lab F: K / D/ST early-season prior, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md)")
say(f"rows: {len(P)} team-weeks 1999-{CUR} (Weeks 3+; {CUR} through Week {LAST_WK_CUR}): K {int((P.pos == 'K').sum())}, D/ST {int((P.pos == 'DST').sum())}")
say(f"check: default identical to the live kdst_log.py on {parity_n} weeks: {'yes' if parity_bad == 0 else f'NO ({parity_bad} differ)'}")
late = P[~early]; ok9 = all((late[f"w{w}"] == late["w0.0"]).all() for w in GRID)
say(f"check: Weeks 9+ identical to base for every w: {'yes' if ok9 else 'NO'}")
moved = {pos: float((P[early & (P.pos == pos)]["w0.5"] - P[early & (P.pos == pos)]["w0.0"]).abs().max()) for pos in ["K", "DST"]}
say(f"check: non-degenerate, largest Weeks 3-8 move at w = 0.5: K {moved['K']:.2f}, D/ST {moved['DST']:.2f}")
# failure injection 2: a season with no K or D/ST rows is left out, not scored as 0
zero = [(pos, y) for (pos, y), g in P.groupby(["pos", "season"]) if (g.actual == 0).all()]
say(f"check: no season scored with all-zero actuals (a missing K / D/ST file would show as one): {'yes' if not zero else f'NO {zero}'}")
# failure injection: a team with no last season keeps the base number
y0, wk0 = 2019, 5
pr = KL.prev_rates(y0); drop = sorted(pr[0])[0]
KL.prev_rates = lambda y: ({k: v for k, v in pr[0].items() if k != drop}, pr[1], {k: v for k, v in pr[2].items() if k != drop}, pr[3]) if y == y0 else pcache.setdefault(y, prv(y))
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats")); KL.DATA = tmp; cache.clear()
for f in ("2018.json", "2019.json"): shutil.copy(os.path.join(REPO, "data/stats", f), os.path.join(tmp, "stats", f))
gy = G[G.season == y0]
json.dump({"season": y0, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team),
          None if pd.isna(r.spread_line) else float(r.spread_line), None if pd.isna(r.total_line) else float(r.total_line), r.roof if isinstance(r.roof, str) else None,
          None if pd.isna(r.home_score) else int(r.home_score), None if pd.isna(r.away_score) else int(r.away_score)] for r in gy.itertuples()]}, open(os.path.join(tmp, "lines.json"), "w"))
b0, v0 = KL.ours(y0, wk0), KL.ours(y0, wk0, prior_w=(1.0, 1.0))
shutil.rmtree(tmp, ignore_errors=True)
say(f"check: failure injection, {drop} given no last season ({y0} Week {wk0}): {'base number kept' if v0.get(drop) == b0.get(drop) else 'CHANGED (bug)'}; "
    f"others move: {'yes' if any(v0[t] != b0[t] for t in b0 if t != drop) else 'no'}")

# walk-forward w: each season the w with the lowest Weeks 3-8 MAE on every season from 2000 before it
E = P[early].copy()
for w in GRID: E[f"e{w}"] = (E[f"w{w}"] - E.actual).abs()
def pick(pos, S):
    X = E[(E.pos == pos) & E.season.between(2000, S - 1)]
    return min(PICK, key=lambda w: X[f"e{w}"].mean())   # PLAN.md: the pick is among 0.25-1.0 (0 = base is the yardstick, not a choice)
def spear(df, col):
    return df.groupby(["season", "week"]).apply(lambda g: g[col].corr(g.actual, method="spearman"), include_groups=False)
SORTED = {k: np.sort(g.actual.values)[::-1] for k, g in P.groupby(["pos", "season", "week"])}
def slots(pos, y):
    arrs = [a for (p, s, w), a in SORTED.items() if p == pos and y - 3 <= s < y]
    n = min(len(a) for a in arrs) if arrs else 0
    return np.mean([a[:n] for a in arrs], axis=0) if arrs and n else None
def gap(score, actual, sl, n=12):
    pr = (-score).argsort().argsort(); ar = pd.Series(-actual).rank(method="min").values.astype(int) - 1
    sel = set(np.where(pr < n)[0]) | set(np.where(ar < n)[0]); cap = len(sl) - 1
    return float(sum(abs(sl[min(pr[i], cap)] - sl[min(ar[i], cap)]) for i in sel))
for pos in ["K", "DST"]:
    S_ = [S for S in range(FIRST_SCORE, CUR + 1) if ((E.pos == pos) & (E.season == S)).any()]
    sel = {S: pick(pos, S) for S in S_}
    X = E[(E.pos == pos) & E.season.isin(S_)].copy(); X["var"] = X.apply(lambda r: r[f"w{sel[r.season]}"], axis=1)
    X["d"] = (X["var"] - X.actual).abs() - (X["w0.0"] - X.actual).abs()
    Wd = X.assign(k=X.season * 100 + X.week).groupby("k").d.agg(["sum", "count"]); s, c = Wd["sum"].values, Wd["count"].values
    ix = rng.integers(0, len(s), (NB, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); a = 0.10 / 2
    lo, hi = np.percentile(bs, 100 * a / 2), np.percentile(bs, 100 * (1 - a / 2))
    won = sum(X[X.season == S].d.mean() < 0 for S in S_)
    rho = spear(X, "var").mean() - spear(X, "w0.0").mean()
    gp = []
    for (S, w), g in X.groupby(["season", "week"]):
        sl = slots(pos, S)
        if sl is not None and len(g) >= 15: gp.append(gap(g["var"].values, g.actual.values, sl) - gap(g["w0.0"].values, g.actual.values, sl))
    ok = hi < 0 and won >= int(np.ceil(2 * len(S_) / 3)) and rho >= 0 and moved[pos] > 0.1
    say(f"\n## {pos}, Weeks 3-8, {S_[0]}-{S_[-1]} ({len(S_)} seasons, {len(X)} team-weeks)")
    say(f"w picked by season: " + ", ".join(f"{S} {sel[S]:g}" for S in S_))
    say(f"MAE: base {(X['w0.0'] - X.actual).abs().mean():.4f}, variant {(X['var'] - X.actual).abs().mean():.4f}; diff {X.d.mean():+.4f} "
        f"(boot mean {bs.mean():+.4f}) [{lo:+.4f}, {hi:+.4f}] (90%, Bonferroni k = 2); better in {won} of {len(S_)} seasons")
    say(f"Spearman within week: {rho:+.4f}; FantasyPros-style gap (top 12, 3-season slots): {np.mean(gp):+.2f} on {len(gp)} weeks")
    say(f"-> {'PASS' if ok else 'no pass'} (bar: range below 0, better in >= two-thirds of seasons, Spearman not worse, a move over 0.1)")
    for w in GRID:
        say(f"   fixed w = {w:g}: MAE diff vs base {(X[f'e{w}'] - X['e0.0']).mean():+.4f}")
open(OUT, "w").write("\n".join(lines) + "\n")
