#!/usr/bin/env python3
"""R12: the lines stand-in's window and home edge (shadow; PLAN.md in this folder, filed before the run).

For each season 1999-2025 and as-of week W = 1..17, lines of weeks <= W are posted; the stand-in (kdst_log.py
lines_index; index.html linesIdx) estimates each team's implied total for weeks W+1..W+4; target = the real (closing)
implied total. Grid: window 4 / 6 (live) / 8 / 10 / all x home edge 0 / 0.8 (live) / 1.2 / 1.6. Bar: MAE diff vs live,
90% bootstrap over season x as-of week clusters (3,000, Bonferroni k = 19) below 0, better in 18 of 27 seasons.
usage: python3 -I r12.py REPO GAMES_CSV OUT_FILE
"""
import importlib.util, os, sys, tempfile
import numpy as np, pandas as pd

REPO, GAMES, OUT = sys.argv[1:4]
FIRST, LAST, NB = 1999, 2025, 3000
WINDOWS = [4, 6, 8, 10, None]; HOMES = [0.0, 0.8, 1.2, 1.6]; LIVE = (6, 0.8); K = len(WINDOWS) * len(HOMES) - 1
rng = np.random.default_rng(12)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
spec = importlib.util.spec_from_file_location("kl", os.path.join(REPO, "scripts/proj/kdst_log.py")); KL = importlib.util.module_from_spec(spec); spec.loader.exec_module(KL)


def standin(posted, todo, window, home):
    """posted: [(w, h, a, sp, tot)] sorted by week; todo: [(w, h, a)]. Returns {(team, w): implied} for todo games,
    the same arithmetic as kdst_log.lines_index with the window and home edge as parameters."""
    per = {}
    for w, h, a, sp, tot in posted:
        hi = (tot + sp) / 2; ai = tot - hi
        per.setdefault(h, []).append((hi, ai)); per.setdefault(a, []).append((ai, hi))
    last = {t: (L if window is None else L[-window:]) for t, L in per.items()}
    allv = [x[0] for L in last.values() for x in L]
    lgi = sum(allv) / len(allv) if allv else 22.5
    off = {t: sum(x[0] for x in L) / len(L) - lgi for t, L in last.items()}
    de = {t: sum(x[1] for x in L) / len(L) - lgi for t, L in last.items()}
    out = {}
    for w, h, a in todo:
        out[(h, w)] = lgi + off.get(h, 0) + de.get(a, 0) + home
        out[(a, w)] = lgi + off.get(a, 0) + de.get(h, 0) - home
    return out


# failure injection (PLAN): nothing posted -> 22.5 +/- home in every cell; a team with fewer lines than the window uses them
for win in WINDOWS:
    for hm in HOMES:
        e = standin([], [(3, "A", "B")], win, hm)
        assert abs(e[("A", 3)] - (22.5 + hm)) < 1e-12 and abs(e[("B", 3)] - (22.5 - hm)) < 1e-12
one = standin([(1, "A", "B", 3.0, 45.0)], [(2, "A", "C")], 10, 0.0)   # A has 1 line, window 10: uses it
assert abs(one[("A", 2)] - (24.0 + 0)) < 1e-12, one

G = pd.read_csv(GAMES, low_memory=False); G = G[(G.game_type == "REG") & G.season.between(FIRST, LAST)]
G = G.sort_values(["season", "week", "gameday", "gametime"])
rows, par_n, par_bad, moved = [], 0, 0, {c: 0 for c in [(w, h) for w in WINDOWS for h in HOMES]}
for y, gy in G.groupby("season"):
    gl = [(int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), float(r.spread_line), float(r.total_line)) for r in gy.itertuples()]
    maxw = max(g[0] for g in gl)
    for W in range(1, 18):
        posted = [g for g in gl if g[0] <= W]
        todo = [g for g in gl if W < g[0] <= W + 4]
        if not todo: continue
        est = {c: standin(posted, [(g[0], g[1], g[2]) for g in todo], *c) for c in moved}
        if W % 4 == 1 and y % 3 == 0:   # parity: the live cell = kdst_log.lines_index on the same posted / unposted file
            by, _ = KL.lines_index({"g": [[g[0], g[1], g[2], g[3] if g[0] <= W else None, g[4] if g[0] <= W else None, None, None, None] for g in gl]})
            for k, v in est[LIVE].items():
                par_n += 1; par_bad += int(abs(by[k]["imp"] - v) > 1e-9 or by[k]["src"] != "est")
        for c in moved:
            moved[c] += sum(abs(est[c][k] - est[LIVE][k]) > 1e-9 for k in est[LIVE])
        for w, h, a, sp, tot in todo:
            hi = (tot + sp) / 2
            for t, tgt in ((h, hi), (a, tot - hi)):
                rows.append(dict(season=y, aw=W, hz=w - W, team=t, target=tgt, **{f"{c[0]}|{c[1]}": est[c][(t, w)] for c in moved}))
P = pd.DataFrame(rows); cols = [f"{c[0]}|{c[1]}" for c in moved]; live = f"{LIVE[0]}|{LIVE[1]}"
say(f"# R12: lines stand-in window x home edge, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow; PLAN.md filed first)")
say(f"window: {FIRST}-{LAST} ({P.season.nunique()} seasons), as-of weeks 1-17, horizons 1-4; {len(P)} team-estimates "
    f"({', '.join(f'h{h} {int((P.hz == h).sum())}' for h in range(1, 5))}); target = the closing implied team total")
say(f"check: live cell = kdst_log.py lines_index on {par_n} estimates: {'yes' if par_bad == 0 else f'NO ({par_bad})'}")
say("check: failure injection (nothing posted -> 22.5 +/- edge; short history uses what it has): yes (asserted)")
deg = [c for c in moved if c != LIVE and moved[c] == 0]
say(f"check: non-degenerate grid, every cell moves estimates vs live: {'yes' if not deg else f'NO {deg}'}")
if deg: open(OUT, "w").write("\n".join(lines) + "\n"); sys.exit(1)
mae = {c: (P[c] - P.target).abs().mean() for c in cols}
say("\nMAE of the stand-in implied total (points), all rows; rows = window, columns = home edge")
say("  window   " + "".join(f"{h:>8.1f}" for h in HOMES))
for w in WINDOWS:
    say(f"  {('all' if w is None else w):<8} " + "".join(f"{mae[f'{w}|{h}']:>8.4f}" for h in HOMES))
S = sorted(P.season.unique()); need = int(np.ceil(2 * len(S) / 3)); cl = (P.season * 100 + P.aw).values
say(f"\nvs live ({LIVE[0]} games, +{LIVE[1]}): MAE diff, 90% cluster bootstrap ({NB}, Bonferroni k = {K}), seasons better (need {need})")
res = {}
for c in cols:
    if c == live: continue
    d = (P[c] - P.target).abs() - (P[live] - P.target).abs()
    W_ = d.groupby(cl).agg(["sum", "count"]).values; ix = rng.integers(0, len(W_), (NB, len(W_)))
    bs = W_[ix, 0].sum(1) / W_[ix, 1].sum(1); a = 0.10 / K; lo, hi = np.percentile(bs, [100 * a / 2, 100 * (1 - a / 2)])
    won = sum(d[P.season == s].mean() < 0 for s in S); ok = hi < 0 and won >= need; res[c] = (d.mean(), lo, hi, won, ok)
    say(f"  {c:<8} {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]  {won:>2} of {len(S)}  {'PASS' if ok else ''}")
passing = [c for c in res if res[c][4]]
best = min(passing, key=lambda c: mae[c]) if passing else None
say(f"\ncandidate: {best or 'none (live stays)'}")
say("\nby horizon (MAE): live" + (f" vs {best}" if best else ""))
for h in range(1, 5):
    q = P[P.hz == h]
    say(f"  {h} week{'s' if h > 1 else ''} out: {(q[live] - q.target).abs().mean():.4f}" + (f" / {(q[best] - q.target).abs().mean():.4f}" if best else ""))
if best:   # home-field edges have shrunk lately: the candidate's season-by-season difference, last 8 seasons
    for c in dict.fromkeys([best, "10|0.8", "8|0.8"]):   # (added after the first run: the 1.2 edge looked off for recent seasons; labelled post hoc)
        d = (P[c] - P.target).abs() - (P[live] - P.target).abs()
        say(f"{c} vs live by season (last 8){'' if c == best else ' [post hoc]'}: " + ", ".join(f"{s} {d[P.season == s].mean():+.3f}" for s in S[-8:])
            + f"; 2021-2025 together {d[P.season >= 2021].mean():+.4f}")
    hfa = {s: ((G[G.season == s].spread_line)).mean() for s in S[-8:]}
    say("real home edge in the lines (mean spread / 2, home minus away implied / 2) by season: " + ", ".join(f"{s} {v / 2:+.2f}" for s, v in hfa.items()))
say("\n## Where I'd look hardest for my own error")
say("- The target is the closing line; earlier in the week a posted line can differ, so 'the real one' means closing.")
say("- Early as-of weeks have 1-3 lines per team, so the 4-game and all-season windows coincide there.")
say("- Downstream D/ST / K MAE (PLAN secondary) is run only for a candidate; with none it is skipped.")
open(OUT, "w").write("\n".join(lines) + "\n")
