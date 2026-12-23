"""Two things about the Cheat Sheet's rest-of-season model (scripts/proj/ros_model.py), found Dec 23 while filing the lost training games. Uses the site's own functions; nothing is scored
against results.
1. Old team codes: the schedule's SD and OAK beside the stats file's LAC and LV drop those players from its training, as in build_proj.py (impact_teamcodes.py).
2. Its chance to play jumps when its training data barely changes: one past player-season left out, one input changed by a billionth, and the last two files on the site, built from the same weeks.

usage: SB_RAW=... python3 impact_ros.py [site root]   (about 2 minutes; writes nothing)"""
import json, os, random, subprocess, sys
import pandas as pd
RAW = os.environ["SB_RAW"]; ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "proj"))
import build_ros as B, ros_model as M
SEASON, K, OLD = 2026, 15, {"OAK": "LV", "SD": "LAC", "STL": "LA"}
coef = json.load(open(os.path.join(ROOT, "scripts", "proj", "ros_coef.json"))); games = pd.read_csv(f"{RAW}/games.csv", low_memory=False); fit, load = M.fit_models, M.load
W = dict(pass_yd=.04, pass_td=4, pass_int=-1, rush_yd=.1, rush_td=6, rec=1, rec_yd=.1, rec_td=6, fum_lost=-2, two_pt=2)
rows = []


def run(edit=lambda t: t, codes=False):
    def ld(raw, seasons):
        df, tg = load(raw, seasons)
        return (df, tg.assign(team=tg.team.replace(OLD), opp=tg.opp.replace(OLD))) if codes else (df, tg)
    def ft(t): rows.append(len(t)); return fit(edit(t))
    M.load, M.fit_models = ld, ft
    p = B.project(RAW, SEASON, K, coef, games).set_index("pid"); p["pts"] = sum(w * p[s] for s, w in W.items()); return p


def say(name, a, b):
    d, g = (100 * (b.avail - a.avail)).abs(), (b.pts - a.pts).abs()
    print(f"{name}: chance to play moves {d.mean():.2f} points on average, {d.max():.1f} at most, 2+ for {(d >= 2).sum()}, 5+ for {(d >= 5).sum()} of {len(d)}; full PPR points a game when he plays {g.mean():.2f}, {g.max():.2f}")


def less(seed):
    def f(t):
        r = random.Random(seed); y = r.choice(sorted(t.season.unique())); p = r.choice(sorted(t[t.season == y].pid.unique())); return t[~((t.season == y) & (t.pid == p))]
    return f


print(f"{SEASON} after Week {K}, {M.FIRST + 1}-{SEASON - 1} at cutoffs {M.CUTOFFS}")
base = run(); new = run(codes=True); print(f"training rows (a player at a cutoff): {rows[0]} live, {rows[1]} with the codes matched ({rows[1] - rows[0]} lost: Chargers 2016, Raiders 2016-19)")
say("codes matched", base, new)
for s in (1, 2, 3): say(f"one past player-season left out, draw {s}", base, run(less(s)))
say("targets a game changed by a billionth", base, run(lambda t: t.assign(std_targets=t.std_targets * (1 + 1e-9))))
say("the same data again", base, run())
A, C = (json.loads(subprocess.run(["git", "-C", ROOT, "show", f"{c}:data/ros.json"], capture_output=True, text=True, check=True).stdout) for c in ("e318bdb^", "e318bdb"))
d = [100 * abs(A["players"][k]["avail"] - C["players"][k]["avail"]) for k in A["players"] if k in C["players"]]; g = max(abs(x - y) for k in A["players"] if k in C["players"] for x, y in zip(A["players"][k]["pg"], C["players"][k]["pg"]))
print(f"the site's own file, {A['updated']} against {C['updated']}, both through Week {C['through']}: chance to play {sum(d) / len(d):.2f} on average, {max(d):.1f} at most, 2+ for {sum(x >= 2 for x in d)}, 5+ for {sum(x >= 5 for x in d)} of {len(d)}; no stat a game moved more than {g:.3f}")
