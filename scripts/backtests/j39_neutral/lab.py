#!/usr/bin/env python3
"""J39 (neutral sites) and J30 (old team codes), the two January fixes to build_proj.py's training rows, each alone and then together. PLAN.md. Bug fixes: the question is only whether error gets
worse. Copies of the live builder with the patches below (an anchor that isn't there exactly once stops the run), each season projected by a fit on the seasons before it.
  python3 -I lab.py --prep  RAW              the games each fix touches; no projection
  python3 -I lab.py --check RAW              the real training rows of each build side by side: flags and row counts only, no projection
  python3 -I lab.py --score RAW OUT_DIR      after the season is final: the four builds, then the comparison
RAW = build_proj.py's folder (stats_, snaps_, ep_, inj_ files, games.csv, db_playerids.csv), refreshed."""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np
import pandas as pd
import neutral
from season_final import BUILD, require_final
from stamp import stamp

CODES = {"STL": "LA", "SD": "LAC", "OAK": "LV"}   # J30: the schedule file's old codes, the stats files' one code (build_stats.py's TEAM)
SRC = open(os.path.join(REPO, "scripts/proj/build_proj.py")).read()
A_GAMES = '    games = games[games.game_type == "REG"].copy()\n'
A_HM, A_AW = '"is_home": 1.0, "team_spread": sc.spread_line', '"is_home": 0.0, "team_spread": -sc.spread_line'
P_NEUTRAL = [(A_GAMES, A_GAMES + "    import neutral as _n; _ch, _un = _n.fix(games); print('neutral: roofs changed', len(_ch), 'unknown stadiums', _un)\n"),
             (A_HM, '"is_home": 1.0 - sc.neutral, "team_spread": sc.spread_line')]   # the away side's 0 is right already
P_CODES = [("    cur = int(games.season.max())\n", f"    games['home_team'] = games.home_team.replace({CODES!r}); games['away_team'] = games.away_team.replace({CODES!r})\n    cur = int(games.season.max())\n")]
VARIANTS = {"base": [], "neutral": P_NEUTRAL, "codes": P_CODES, "both": P_NEUTRAL + P_CODES}
FIRST = 2014   # the first season with one before it to train on (FIRST_TRAIN 2013)
HOOK = '    test["proj"] = predict_ppr(train, test); test["proj6"] = np.nan\n'
DUMP = HOOK + f'''    _h = []
    for _S in range({FIRST}, cur + 1):
        _tr, _te = train[train.season < _S], train[train.season == _S]
        if len(_te):
            _h.append(_te[["player_id", "season", "week", "position", "team", "ppr", "is_home", "is_dome"]].assign(proj=predict_ppr(_tr, _te)))
    pd.concat(_h).to_pickle(os.environ["LAB_OUT"]); return
'''
CHECK = '    train[["player_id", "season", "week", "team", "is_home", "is_dome", "implied_team_total"]].to_pickle(os.environ["LAB_OUT"]); return\n'
OFFLINE = [('fresh=(y == cur))', 'fresh=False)'), ('get(GAMES_URL, "games.csv", fresh=True)', 'get(GAMES_URL, "games.csv", fresh=False)')]


def patched(name, dump=DUMP):
    src = SRC
    for a, b in [(HOOK, dump)] + OFFLINE + VARIANTS[name]:
        if src.count(a) != 1:
            sys.exit(f"{name}: anchor not found exactly once: {a[:70]}")
        src = src.replace(a, b)
    return src


def build(name, raw, out, dump=DUMP):
    """The builder skips a season that is over ("nothing to project"), so the last week of the newest season is handed to it as unplayed: its rows are target rows then, not training ones, and
    that week is left out of every variant alike."""
    d = tempfile.mkdtemp(); f = os.path.join(d, "build_proj.py"); open(f, "w").write(patched(name, dump)); r2 = os.path.join(d, "raw"); os.makedirs(r2)
    for x in os.listdir(raw):
        if x != "games.csv": os.symlink(os.path.abspath(os.path.join(raw, x)), os.path.join(r2, x))
    g = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False); reg = g[g.game_type == "REG"]; cur = reg.season.max(); last = reg[reg.season == cur]
    if last.home_score.notna().all():
        g.loc[(g.season == cur) & (g.game_type == "REG") & (g.week == last.week.max()), ["home_score", "away_score"]] = np.nan
    g.to_csv(os.path.join(r2, "games.csv"), index=False)
    for m, p in (("weather.py", "scripts/proj"), ("ranges.py", "scripts/proj"), ("stadiums.json", "scripts/proj"), ("mix.py", "scripts/proj"), ("neutral.py", "scripts/backtests/j39_neutral")):
        q = os.path.join(REPO, p, m)
        if os.path.exists(q): open(os.path.join(d, m), "wb").write(open(q, "rb").read())
    env = dict(os.environ, LAB_OUT=os.path.abspath(out), PROJ_LOCAL_IDS="1", PROJ_OFFSEASON="1", PROJ_RANGES_OFF="1", PYTHONPATH=d)
    r = subprocess.run([sys.executable, f, r2, os.path.join(d, "proj.json")], env=env, capture_output=True, text=True)
    if not os.path.exists(out): sys.exit(f"{name}: the builder stopped before the dump\n{r.stdout[-1500:]}\n{r.stderr[-2500:]}")
    print(name, "built;", "; ".join(l.strip() for l in r.stdout.splitlines() if l.startswith("neutral:")), flush=True)


def compare(a, b, draws=3000, seed=1):
    """Squared error of b minus a on the rows both have. By season, and pooled with a 90% range by season-week. verdict: 'stop' only if worse with the whole range above 0."""
    k = ["player_id", "season", "week"]; m = a[k + ["position", "ppr", "proj"]].merge(b[k + ["proj"]], on=k, suffixes=("", "_b"), validate="1:1")
    m["d"] = (m.proj_b - m.ppr) ** 2 - (m.proj - m.ppr) ** 2
    g = m.groupby(["season", "week"]).d.agg(["sum", "size"]).to_numpy(); rng = np.random.default_rng(seed); i = rng.integers(0, len(g), (draws, len(g)))
    q = np.quantile(g[i, 0].sum(1) / g[i, 1].sum(1), [.05, .95]); by = m.groupby("season").d.mean()
    return dict(rows=len(m), moved=int((abs(m.proj_b - m.proj) > 1e-9).sum()), mean=m.d.mean(), lo=q[0], hi=q[1], worse=int((by > 0).sum()), seasons=len(by), by=by.round(4).to_dict(),
                bias=(float((m.proj - m.ppr).mean()), float((m.proj_b - m.ppr).mean())), gained=len(b) - len(m), lost=len(a) - len(m), verdict="stop" if q[0] > 0 else "go")


def prep(raw):
    g = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False); g = g[(g.game_type == "REG") & (g.season >= 2013)].copy(); ch, un = neutral.fix(g); n = g[g.neutral == 1]
    print(f"neutral regular-season games since 2013: {len(n)} ({n.season.value_counts().sort_index().to_dict()})"); print("indoors / outdoors changes:"); [print("  ", x) for x in ch]; print("stadiums not in the list:", un or "none")
    print("games under an old team code:", int((g.home_team.isin(CODES) | g.away_team.isin(CODES)).sum()))


def check(raw):
    d = tempfile.mkdtemp(); T = {}
    for v in VARIANTS: build(v, raw, os.path.join(d, v), CHECK); T[v] = pd.read_pickle(os.path.join(d, v))
    g = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False); g = g[(g.game_type == "REG") & (g.location == "Neutral")]; N = {(r.season, r.week, t) for r in g.itertuples() for t in (r.home_team, r.away_team)}
    k = ["player_id", "season", "week"]; b = T["base"]; nk = lambda t: pd.Series([x in N for x in zip(t.season, t.week, t.team)], index=t.index)
    m = b.merge(T["neutral"], on=k, suffixes=("", "_n"), validate="1:1"); neu = nk(m); h = m.is_home != m.is_home_n; r = m.is_dome != m.is_dome_n
    print(f"training rows: " + ", ".join(f"{v} {len(t)}" for v, t in T.items())); print(f"neutral fix: home flag changed on {int(h.sum())} rows, roof on {int(r.sum())}; outside neutral games: {int((h & ~neu).sum())} and {int((r & ~neu).sum())}")
    print(f"home flags left on neutral rows: {int((m.is_home_n[neu] != 0).sum())}; lines changed anywhere: {int((m.implied_team_total != m.implied_team_total_n).sum())}")
    x = T["codes"].merge(b[k], on=k, how="left", indicator=True); x = x[x._merge == "left_only"]; print("codes fix, rows gained by team and seasons:", x.groupby("team").season.agg(["min", "max", "size"]).to_dict("index"), "| rows lost:", len(b.merge(T["codes"][k], on=k, how="left", indicator=True).query("_merge == 'left_only'")))


def score(raw, out):
    require_final(os.path.join(raw, "games.csv"), BUILD); print(stamp(__file__)); os.makedirs(out, exist_ok=True); R = {}
    for v in VARIANTS:
        p = os.path.join(out, v + ".pkl")
        if not os.path.exists(p): build(v, raw, p)
        R[v] = pd.read_pickle(p)
    assert (R["neutral"].is_home != R["base"].is_home).any(), "the fix changed no home flag: not a test"
    for v in ("neutral", "codes", "both"):
        c = compare(R["base"], R[v]); print(f"\n{v} against today's builder: {c['rows']} rows, {c['seasons']} seasons from {FIRST}, {c['moved']} projections moved; rows gained {c['gained']}, lost {c['lost']}")
        print(f"  squared error {c['mean']:+.4f} [{c['lo']:+.4f}, {c['hi']:+.4f}]; worse in {c['worse']} seasons; bias {c['bias'][0]:+.3f} -> {c['bias'][1]:+.3f}; by season {c['by']}")
        print("  ->", "STOP: worse, with the range clear of 0" if c["verdict"] == "stop" else "goes in (a bug fix: not shown to be worse)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--prep"] and len(a) == 2: prep(a[1])
    elif a[:1] == ["--check"] and len(a) == 2: check(a[1])
    elif a[:1] == ["--score"] and len(a) == 3: score(a[1], a[2])
    else: sys.exit(__doc__)
