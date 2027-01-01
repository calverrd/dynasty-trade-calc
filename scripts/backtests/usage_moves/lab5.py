"""J70 fourth set (PLAN5.md, filed with this file). python3 -W ignore lab5.py REPO FEATS RAW ROSTERS (--dev | --confirm) [--dry]"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROST = sys.argv.pop(4); MODE5 = "--confirm" if "--confirm" in sys.argv else "--dev"; __file__ = os.path.join(HERE, "lab3.py")
exec(compile(open(__file__).read().split('\nif MODE == "--dev":')[0], "lab3.py", "exec"))   # D, E's forecast, set three's inputs, fit / lists / gain / sq: exactly as scored before
TM = dict(LA="LAR", STL="LAR", SL="LAR", SD="LAC", OAK="LV", ARZ="ARI", BLT="BAL", CLV="CLE", HST="HOU"); GRP = lambda p: ("RB",) if p == "RB" else ("WR", "TE")

def status(y):
    d = pd.read_csv(f"{ROST}/roster_weekly_{y}.csv", usecols=["team", "status", "gsis_id", "week", "game_type"], low_memory=False); d = d[d.game_type == "REG"]; d["team"] = d.team.replace(TM); o = {}
    for i, w, t, s in zip(d.gsis_id, d.week, d.team, d.status): o.setdefault((i, w, t), set()).add(s)
    return o
def mates(y):
    _, P = br.load_stats(ROOT, y); tc = br.team_carries(P); SK = {i: p for i, p in P.items() if p["pos"] in br.UTIL_W}; ST = status(y); by = {}; fix = lambda t: TM.get(t, t)
    seen = [bool(ST.get((i, r["w"], fix(r["tm"])))) for i, p in SK.items() for r in p["rows"]]; assert mean(seen) > .98, (y, mean(seen))   # men who played are on that team's roster, or the team codes don't match
    for i, p in SK.items():
        for r in p["rows"]: by.setdefault(r["tm"], {}).setdefault(i, {})[r["w"]] = r
    o = []
    for t in D[D.y == y].itertuples():
        g = [r for r in SK[t.id]["rows"] if r["w"] <= t.W]; now = [r for r in g if t.W - 3 <= r["w"]][-3:]; be = g[:len(g) - len(now)]; nw = now[-1]; long = short = 0.0; role = []
        for j, rs in by[nw["tm"]].items():
            if j == t.id or SK[j]["pos"] not in GRP(t.pos): continue
            pr = [r for w, r in rs.items() if w < nw["w"]]
            if len(pr) < 2: continue
            x = mean([r["xfp"] for r in pr]); x >= 5 and role.append(j)
            if nw["w"] not in rs and sum(r["w"] in rs for r in be) >= 2:
                s = ST.get((j, nw["w"], fix(nw["tm"])))
                if s and s & {"ACT", "INA"}: short += x   # still on the team's active roster that week
                else: long += x
        away = lambda w: frozenset(j for j in role if w not in by[nw["tm"]][j]); same = [r for r in g if r["tm"] == nw["tm"] and away(r["w"]) == away(nw["w"])]; m = meas(same, tc); assert nw in same
        o.append(dict(ix=t.Index, m_long=long, m_short=short, s_n=float(min(6, len(same))), **{f"s_{k}": m[k] for k in MEAS}))
    return pd.DataFrame(o).set_index("ix")
D = D.join(pd.concat([mates(y) for y in range(FIRST, LAST + 1)])); G["mates2"] = ["m_long", "m_short", "bkx"]; G["since"] = ["s_n"] + [f"s_{k}" for k in MEAS]
assert D[G["mates2"] + G["since"]].notna().all().all() and all(D[c].std() > 0 for c in G["mates2"] + G["since"])
by_y = D.groupby("y")[["m_long", "m_short"]].agg(lambda s: (s > 0).mean()); assert by_y.min().min() > .03, by_y   # both kinds exist every season, or the status codes were misread
V = [["mates2"], ["since"], ["clean"], ["halves"], ["mates2", "since"], ["mates2", "clean"], ["mates2", "clean", "halves"], ["mates2", "since", "clean", "halves"]]; F9 = os.path.join(HERE, "out", "chosen5.json"); cols = lambda v: X + [c for k in v for c in G[k]]; tag = "DRY RUN\n" if DRY else ""

if MODE5 == "--dev":
    b = fit(X, "ridge", DEV); assert np.allclose(b[D.y.isin(DEV)], D.pred[D.y.isin(DEV)]); lb, sb = lists(b, DEV), sq(b, DEV); g0, p0 = gain(lb, "bx"), gain(lb, "bp"); ok_ = []
    print(f"{tag}players with a missing teammate, by kind: long {(D.m_long > 0).mean():.0%} of rows, short {(D.m_short > 0).mean():.0%}; since-window longer than the newest game alone {(D.s_n > 1).mean():.0%}")
    print(f"Exploring on {DEV[0]}-{DEV[-1]} only. E: list gain {g0.mean():+.3f}, real points {p0.mean():+.3f}, squared miss {sb.mean():.3f}")
    for v in V:
        q = fit(cols(v), "ridge", DEV); l = lists(q, DEV); s, g, r = sq(q, DEV), gain(l, "bx"), gain(l, "bp"); dy = (g - g0).groupby(level="y").mean(); rp = (r - p0).mean(); same = l.index.isin(lb.index).mean(); assert same < 1, v
        ok = s.mean() < sb.mean() and dy.mean() > 0 and (dy > 0).sum() >= 4 and rp >= 0; ok_ += [(dy.mean(), v)] if ok else []
        print(f"  {' + '.join(v):34} squared miss {s.mean() - sb.mean():+.3f} (better in {(s < sb).sum()} of 6) | list gain {dy.mean():+.3f} (better in {(dy > 0).sum()} of 6) | real points {rp:+.3f} | {same:.0%} same names{'  <- qualifies' if ok else ''}")
    best = max(ok_)[1] if ok_ else []; print(f"chosen by the rule: {best or 'none, no test'}")
    if not DRY: json.dump(best, open(F9, "w"))
else:
    v = json.load(open(F9)) if not DRY else ["mates2"]; assert v, "nothing qualified: no test"
    b, q = D.pred, fit(cols(v), "ridge", CON); lb, l = lists(b, CON), lists(q, CON); d = gain(l, "bx") - gain(lb, "bx"); per = d.groupby(level="y").mean(); pp = (gain(l, "bp") - gain(lb, "bp")).mean(); s = sq(q, CON) - sq(b, CON); same = l.index.isin(lb.index).mean(); assert same < .99, "the challenger changes almost nothing"
    B = [g.values[i:i + 4] for _, g in d.groupby(level="y") for i in range(0, len(g), 4)]; bs = [np.concatenate([B[i] for i in rng.integers(0, len(B), len(B))]).mean() for _ in range(20000)]; lo, hi = np.percentile(bs, [5 / 9, 100 - 5 / 9])
    print(f"{tag}Look 9, {' + '.join(v)}, {CON[0]}-{CON[-1]}: list gain {gain(lb, 'bx').mean():+.3f} -> {gain(l, 'bx').mean():+.3f} ({d.mean():+.3f}, k=9 range {lo:+.3f} to {hi:+.3f}), better in {(per > 0).sum()} of 4 seasons; real points {pp:+.3f}; squared miss {s.mean():+.3f}, better in {(s < 0).sum()} of 4; {same:.0%} same names: "
          f"{'PASS' if lo > 0 and (per > 0).sum() >= 3 and pp >= 0 else 'fail'}")
