#!/usr/bin/env python3
"""J7: does scaling the shown projection toward each team's betting-line total make it better, on closing lines AND on Tuesday's? PLAN.md has the rule. Lab only, nothing live is written.
  python3 -I lab.py --step0 LAB RAW REPO                the shown number rebuilt, against Dec 22's printout, and this file's step against the scorecard's on every saved snapshot
  python3 -I lab.py --score LAB RAW REPO LINES.csv      after the season is final: the test, then the 2026 vetoes
LAB, RAW = the two folders of stack_lab/README.md, after nocons.py (LAB: nocons.pkl, stack.pkl; RAW: sleeper_all.pkl, stats_<year>.csv, games.csv). LINES = j34_line_days/lines_asof.py's file.
The step is scorecard.py's "tdgm": for each team and group (run = RB, pass = QB / WR / TE), target = a + b x implied total + c x spread, fit on 2020 to the season before;
new = shown x (target / (the group's projected sum x k)) ^ 0.5. The coefficients come from scorecard.py's own function, and k and the power are its constants."""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np
import pandas as pd

POS = ["QB", "RB", "WR", "TE"]
TEST, CHECK = [2022, 2023, 2024, 2025], [2026]
MODEL = "E+ model, ranks missing"      # nocons.py's column for what the page shows: the learned mix with the expert ranks off (build_proj.CONSENSUS_ON = False)
WINS = 3                               # seasons of TEST that must be better (the Dec 22 mix's own bar)
DRAWS, ALPHA = 3000, 0.10
DEC22 = {"inc": 5.8603, "page": 5.8487}   # stack_lab/out/no_consensus.txt, 2022-2025 RMSE
KEY = ["season", "week", "team", "grp"]


def scorecard(raw, repo):
    """scripts/proj/scorecard.py as a module (it reads its two folders from the command line when it loads)."""
    old = sys.argv; sys.argv = ["scorecard.py", raw, os.path.join(repo, "data")]
    try:
        s = importlib.util.spec_from_file_location("scorecard_live", os.path.join(repo, "scripts/proj/scorecard.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    finally:
        sys.argv = old
    return m


def group(pos):
    return np.where(pd.Series(pos) == "RB", "run", "pass")


def page_number(z):
    """What the page shows, by mix.py's rule: today's blend plus the correction where we have a number of our own, else Sleeper alone; never below 0."""
    return pd.Series(np.where(z.has_ours > 0, z[MODEL], z.inc), index=z.index).clip(lower=0)


def by_team(g):
    """Two rows a game: each side's implied total and spread (positive = favored)."""
    side = lambda t, s: pd.DataFrame(dict(season=g.season, week=g.week, team=g[t], spr=s * g.spread_line, tot=g.total_line))
    x = pd.concat([side("home_team", 1), side("away_team", -1)], ignore_index=True); x["imp"] = (x.tot + x.spr) / 2
    return x[["season", "week", "team", "imp", "spr"]]


def steps(sums, lines, coef, k, power=0.5):
    """One factor a season, week, team and group. sums: KEY + `sum`. No line: no factor (NaN). A target at or below 0 can't be scaled toward: the number stays as it is."""
    t = sums.merge(lines, on=["season", "week", "team"], how="left"); c = [coef[s][g] for s, g in zip(t.season, t.grp)]
    t["target"] = [a + b * i + d * s for (a, b, d), i, s in zip(c, t.imp, t.spr)]; ok = (t.target > 0) & (t["sum"] > 0)
    t["f"] = np.where(ok, (t.target.where(ok, 1) / (t["sum"].where(ok, 1) * t.grp.map(k))) ** power, np.where(t.target.isna(), np.nan, 1.0))
    return t


def members(z, stack, sleeper, col):
    """Everybody the page projects for a team that week, with the number it shows: those on the field with Sleeper's number (z), those only we project, and those Sleeper projected who didn't play."""
    a = z[["season", "week", "team", "position"]].assign(v=z[col])
    o = stack[stack.onfield & stack.sl.isna() & stack.inpool & stack.ours.notna()]; b = o[["season", "week", "team", "position"]].assign(v=o.ours)
    on = set(zip(stack.season[stack.onfield], stack.week[stack.onfield], stack.sid[stack.onfield])); s = sleeper[sleeper.spos.isin(POS)]
    s = s[[k not in on for k in zip(s.season, s.week, s.sid)]]; c = pd.DataFrame(dict(season=s.season, week=s.week, team=s.steam.replace({"LAR": "LA", "JAC": "JAX", "OAK": "LV", "WSH": "WAS"}), position=s.spos, v=s.sl))
    m = pd.concat([a, b, c], ignore_index=True); m["grp"] = group(m.position); return m[m.season.isin(z.season.unique())]


def load(lab, raw):
    os.environ["LAB_DIR"], os.environ["RAW_DIR"] = os.path.abspath(lab), os.path.abspath(raw); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "stack_lab")); import join
    join.RAW_ = os.environ["RAW_DIR"]      # join keeps the folder it was first loaded with
    z = pd.read_pickle(os.path.join(lab, "nocons.pkl")).reset_index(drop=True); z["page"] = page_number(z); z["grp"] = group(z.position)
    return z, pd.read_pickle(os.path.join(lab, "stack.pkl")), join.sleeper()


def build(z, stack, sleeper, games, tue, coef, k):
    """z with the step on the shown number and on the old blend, by closing and by Tuesday's lines. Rows without both lines are left out of everything."""
    L = {"close": by_team(games[games.game_type == "REG"]), "tue": by_team(tue)}
    for base in ("page", "inc"):
        sums = members(z, stack, sleeper, base).groupby(KEY).v.sum().rename("sum").reset_index()
        for day, ln in L.items():
            f = steps(sums, ln, coef, k); assert not f.duplicated(KEY).any(); z[f"{base}_{day}"] = z[base] * z[KEY].merge(f[KEY + ["f"]], on=KEY, how="left").f.to_numpy()
    full = z[["page_close", "page_tue", "inc_close", "inc_tue"]].notna().all(axis=1); print(f"{int((~full).sum())} of {len(z)} player-games left out: a line missing on closing or on Tuesday")
    return z[full].reset_index(drop=True)


def matched(r, c, base):
    """c shifted to the base's average by position, so projecting everybody lower can't look like skill (JANUARY_PROCESS 7)."""
    g = r.groupby("position"); return r[c] - g[c].transform("mean") + g[base].transform("mean")


def span(d, r, rng):
    """90% range of the average of d, drawing whole players or whole season-weeks: the wider of the two."""
    best = None
    for g in (r.player_id, r.season * 100 + r.week):
        s = pd.DataFrame(dict(g=np.asarray(g), d=np.asarray(d))).groupby("g").d.agg(["sum", "count"]).to_numpy(); i = rng.integers(0, len(s), (DRAWS, len(s))); x = s[i].sum(1); q = np.quantile(x[:, 0] / x[:, 1], [ALPHA / 2, 1 - ALPHA / 2])
        if best is None or q[1] - q[0] > best[1] - best[0]: best = q
    return best


def compare(r, c, base, title, seed=7):
    """One challenger against one base: every number the rule needs, printed and returned."""
    from slib import ss
    rng = np.random.default_rng(seed); m = matched(r, c, base); d = (m - r.ppr) ** 2 - (r[base] - r.ppr) ** 2; lo, hi = span(d, r, rng); by = d.groupby(r.season).mean(); mae = (m - r.ppr).abs().mean() - (r[base] - r.ppr).abs().mean()
    a, b, n, la, lb = ss(r, c, base); worse = []
    print(f"\n{title} (n {len(r)})\n  squared error {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}], average miss {mae:+.4f}, both after matching the average by position")
    print("  by season: " + ", ".join(f"{s} {v:+.3f}" for s, v in by.items()) + f"\n  raw bias {(r[base] - r.ppr).mean():+.3f} -> {(r[c] - r.ppr).mean():+.3f}; average move {(r[c] - r[base]).abs().mean():.2f} points")
    for p in POS:
        q = r.position == p; l, h = span(d[q], r[q], rng); print(f"  {p}: {d[q].mean():+.3f} [{l:+.3f}, {h:+.3f}]"); worse += [p] if l > 0 else []
    print(f"  start / sit {100 * a:.2f}% against {100 * b:.2f}% ({n} pairs), points lost a pair {la:.3f} against {lb:.3f}")
    return dict(d=d.mean(), lo=lo, hi=hi, wins=int((by < 0).sum()), seasons=len(by), worse=worse, mae=mae, pairs=a - b)


def passes(v):
    return {"range below 0": v["hi"] < 0, f"better in {WINS} of {len(TEST)} seasons": v["wins"] >= WINS, "no position worse": not v["worse"], "average miss not worse": v["mae"] <= 0, "start / sit not worse": v["pairs"] >= 0}


def live(card, seed=7):
    """The live record (the scorecard's `blend_tdgm` against `blend`, the last build before each kickoff), matched by position the same way, from its saved misses. Range over weeks."""
    W = [(k, w["top_down_blend_test"]["final"]) for k, w in sorted(card["weeks"].items()) if w.get("status") == "graded" and "final" in (w.get("top_down_blend_test") or {})]
    if not W: return None
    out = np.zeros((len(W), 2))
    for p in POS:
        x = [(i, f[p]["n"], f[p]["blend"], f[p]["blend_tdgm"]) for i, (_, f) in enumerate(W) if p in f]
        if not x: continue
        shift = sum(n * (c["bias"] - b["bias"]) for _, n, b, c in x) / sum(n for _, n, _, _ in x)
        for i, n, b, c in x: out[i] += [n * (c["rmse"] ** 2 - 2 * shift * c["bias"] + shift ** 2 - b["rmse"] ** 2), n]
    i = np.random.default_rng(seed).integers(0, len(out), (DRAWS, len(out))); z = out[i].sum(1); q = np.quantile(z[:, 0] / z[:, 1], [ALPHA / 2, 1 - ALPHA / 2])
    return dict(weeks=[k for k, _ in W], by=out[:, 0] / out[:, 1], d=out[:, 0].sum() / out[:, 1].sum(), lo=q[0], hi=q[1])


def decide(res, vetoes):
    """PASS only if the shown number passes on closing lines and on Tuesday's, and no 2026 check goes the other way with its range clear of 0."""
    bad = [f"{day}: {k}" for day, v in res.items() for k, ok in passes(v).items() if not ok]; stop = [n for n, v in vetoes.items() if v is not None and v["lo"] > 0]
    return ("NO PASS: " + "; ".join(bad)) if bad else (("VETOED: " + ", ".join(stop)) if stop else "PASS on both")


def parity(sc, repo, games):
    """This file's step on the site's saved snapshots, against scorecard.py's own function: same target, same sum."""
    lines = pd.read_csv(os.path.join(repo, "data/lines-log.csv")); n, gap = 0, 0.0
    for f in sorted(os.listdir(os.path.join(repo, "data/projlog"))):
        log = json.load(open(os.path.join(repo, "data/projlog", f)))
        if "blend" not in log: continue
        S, w = int(log["season"]), int(log["week"]); coef = sc.tdg_coef(games, S)
        for s in log["snaps"]:
            ln = lines[(lines.run == s["run"]) & (lines.season == S) & (lines.week == w)]; there = sc.tdg_sums([s], lines, S, w, log["blend"], coef)
            P = [(r[5], r[6], sc.page_num(r, log["blend"])) for r in s["p"].values() if r[5] and r[6] in POS and not str(r[4]).startswith(sc.OUT_ST + ("Doubtful",))]; m = pd.DataFrame(P, columns=["team", "position", "v"]).dropna()
            m = m.assign(season=S, week=w, grp=group(m.position)); t = steps(m.groupby(KEY).v.sum().rename("sum").reset_index(), by_team(ln), {S: coef}, sc.TDG_KM); t = t[t.target > 0]; mine = {(s["run"], a, g): f for a, g, f in zip(t.team, t.grp, t.f)}
            if set(mine) != set(there): sys.exit(f"{f} {s['run']}: {len(mine)} teams and groups here, {len(there)} in the scorecard")
            for q, (tg, sm) in there.items(): n += 1; gap = max(gap, abs(mine[q] - (tg / (sm * sc.TDG_KM[q[2]])) ** 0.5))
    print(f"the step against scorecard.py's on the saved snapshots: {n} teams and groups, largest gap {gap:.1e}")
    if not n or gap > 1e-9: sys.exit("no match, no test")


def step0(lab, raw, repo):
    games = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False); parity(scorecard(raw, repo), repo, games); z, stack, sleeper = load(lab, raw); r = z[z.season.isin(TEST)]; e = lambda c: float(((r[c] - r.ppr) ** 2).mean() ** 0.5)
    print(f"2022-2025, {len(r)} player-games. Miss (RMSE), here against Dec 22's printout: old blend {e('inc'):.4f} / {DEC22['inc']}, learned mix {e(MODEL):.4f} / {DEC22['page']}; as the page shows it {e('page'):.4f}")
    m = members(z, stack, sleeper, "page"); on = len(z); print(f"team sums: {len(m)} player-games, {len(m) - on} of them only ours or projected and not on the field; teams a week {m.groupby(['season', 'week']).team.nunique().median():.0f}")
    return games, z, stack, sleeper


def score(lab, raw, repo, lines):
    from season_final import require_final, thin
    from stamp import stamp
    sched = require_final(os.path.join(raw, "games.csv"), ("stats",)); print(stamp(__file__)); games, z, stack, sleeper = step0(lab, raw, repo); why = thin(z, "nocons.pkl", sched); (why and sys.exit(why)); sc = scorecard(raw, repo); A = pd.read_csv(lines); coef = {}
    for s in sorted(z.season.unique()):
        coef[s] = sc.tdg_coef(games, int(s))
        if coef[s] is None: sys.exit(f"the raw stats before {s} aren't all in {raw}")
    print("targets (a, b x implied, c x spread): " + "; ".join(f"{s} " + ", ".join(f"{g} {tuple(round(x, 2) for x in c)}" for g, c in v.items()) for s, v in coef.items()))
    r = build(z, stack, sleeper, games, A[A.day == "tue"], coef, sc.TDG_KM); assert (r.page_tue != r.page_close).any(), "Tuesday's lines moved nothing: not a test"
    t, c = r[r.season.isin(TEST)].reset_index(drop=True), r[r.season.isin(CHECK)].reset_index(drop=True); name = {"close": "closing lines", "tue": "Tuesday's lines"}
    res = {name[d]: compare(t, f"page_{d}", "page", f"## The shown number, {name[d]}, 2022-2025 (decides)") for d in name}
    for d in name: compare(t, f"inc_{d}", "inc", f"## The old blend, {name[d]}, 2022-2025 (report only: the form graded live)")
    veto = {f"2026, {name[d]}": compare(c, f"page_{d}", "page", f"## The shown number, {name[d]}, 2026 (veto)") for d in name}; late = c[c.week >= 16].reset_index(drop=True)
    if len(late): compare(late, "page_tue", "page", "## Weeks 16-18 of 2026 alone, Tuesday's lines (report only: the weeks no test has used)")
    v = live(json.load(open(os.path.join(repo, "data/proj-scorecard.json")))); veto["the live record"] = v
    print("\n## The live record, old blend (veto): " + ("no graded week" if v is None else f"squared error {v['d']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}] over {', '.join(v['weeks'])}; by week " + ", ".join(f"{x:+.2f}" for x in v["by"])))
    for d, x in res.items(): print(f"\n{d}: " + "; ".join(f"{k} {'yes' if ok else 'NO'}" for k, ok in passes(x).items()))
    print("\nVERDICT: " + decide(res, veto)); return res, veto


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--step0"] and len(a) == 4: step0(*a[1:])
    elif a[:1] == ["--score"] and len(a) == 5:
        from season_final import once
        with once(os.path.join(HERE, "run.txt"), a[2]): score(*a[1:])
    else: sys.exit(__doc__)
