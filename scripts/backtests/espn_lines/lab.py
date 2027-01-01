#!/usr/bin/env python3
"""J153 (PLAN.md): ESPN's weekly projection again on 2018-2021, which no score with ESPN in has read; and ESPN's stat lines (targets, carries, yards, touchdowns) beside its points.
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab ESPN_DIR=~/more_raw/espn python3 lab.py {--check | --trial | --run}
--check: coverage and the stat ids, no result read. --trial: made-up stat lines only; says nothing of ESPN's points. --run: once. 2026 is never read."""
import glob, importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MODE, PART = sys.argv[1], sys.argv[2:]; sys.argv = ["lab.py", "--check"]; sys.path[:0] = [os.path.join(HERE, "..", "third_source"), os.path.join(HERE, "..")]
from stamp import stamp                     # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401
s_ = importlib.util.spec_from_file_location("j24", os.path.join(HERE, "..", "third_source", "lab.py")); J = importlib.util.module_from_spec(s_); s_.loader.exec_module(J); C = J.C      # J24's rows, holes, ranges and pairs, as they are
OLD, NEW = (2018, 2019, 2020, 2021), (2022, 2023, 2024, 2025); AL = .0125       # two looks: 97.5% each
LEAST = .03                                 # the stat lines have to take at least this off the squared error, a sixth of what ESPN's points took (0.185): less isn't worth eleven more numbers in the morning build. Hand-set before the run (NUMBERS N340)
IDS = {"s_rec_tgt": "58", "s_rec": "53", "s_rec_yd": "42", "s_rec_td": "43", "s_rush_att": "23", "s_rush_yd": "24", "s_rush_td": "25", "s_pass_att": "0", "s_pass_yd": "3", "s_pass_td": "4", "s_int_": "20"}      # ESPN's own stat numbers; --check adds them up to its points
WORTH = {"s_rec": 1, "s_rec_yd": .1, "s_rec_td": 6, "s_rush_yd": .1, "s_rush_td": 6, "s_pass_yd": .04, "s_pass_td": 4, "s_int_": -2}
HOLD = .005                                 # a gap is held to what 99 of 100 men at the position show in the training seasons: one receiver thrown in at quarterback (2020) otherwise moves a whole season (seen in the trial, on made-up gaps). Hand-set (NUMBERS N340)
LINES = ["d" + c[1:] for c in IDS]           # ESPN's number less Sleeper's, stat by stat


def lines():
    E = pd.concat([pd.read_csv(f, dtype={"espn_id": str}, usecols=["season", "week", "espn_id", "pos", "proj", "proj_stats"]) for f in sorted(glob.glob(os.path.join(os.path.expanduser(os.environ["ESPN_DIR"]), "espn_proj_20*.csv.gz")))]); E = E[E.pos.isin(C.POS) & E.season.between(2018, 2025)].reset_index(drop=True)
    S = [json.loads(x) if isinstance(x, str) else {} for x in E.proj_stats]
    for c, i in IDS.items(): E["e" + c[1:]] = [float(x.get(i, 0) or 0) for x in S]
    E["other"] = [float(x.get("72", 0) or 0) for x in S]
    I = pd.read_csv(os.path.join(os.path.expanduser(os.environ["RAW_DIR"]), "db_playerids.csv"), low_memory=False)[["gsis_id", "espn_id"]].dropna(); I["espn_id"] = pd.to_numeric(I.espn_id, errors="coerce"); I = I.dropna(); I["espn_id"] = I.espn_id.astype(int).astype(str); I = I.drop_duplicates("espn_id").drop_duplicates("gsis_id")
    return E.merge(I, on="espn_id").rename(columns={"gsis_id": "player_id"}).drop_duplicates(["season", "week", "player_id"])


def rows():
    G, F = J.rows(); G = J.mended(G); E = lines()[["season", "week", "player_id", "other"] + ["e" + c[1:] for c in IDS]]; E["player_id"] = E.player_id.astype(object); n = len(G); G = G.merge(E, on=["season", "week", "player_id"], how="left"); assert len(G) == n and G.season.max() <= 2025; return put(G), F
def put(G):
    """a man without an ESPN number (or in the hole of 2023's Week 1) has no gap in any stat"""
    for c, d in zip(IDS, LINES): G[d] = (G["e" + c[1:]] - G[c]).where(G.has_es > 0).fillna(0)
    return G


def season(G, S, F, want=("now", "new", "lines")):
    """2018-2021: fits on 2022-2025 alone, so that not one of the four helps another. 2022-2025: fits on the seasons before, as the live form"""
    FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS; tr, te = G[G.season.isin(NEW) if S in OLD else G.season < S].copy(), G[G.season == S].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0; assert S not in set(tr.season)
    for x in (tr, te): x["ep"] = C.curve(tc, x); x["E"] = (x.inc + C.WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
    for p in C.POS:
        lo, hi = tr.loc[tr.position == p, LINES].quantile(HOLD), tr.loc[tr.position == p, LINES].quantile(1 - HOLD)
        for x in (te, tr): m = x.position == p; x.loc[m, LINES] = x.loc[m, LINES].clip(lo, hi, axis=1)
    for c, f in (("now", FE), ("new", FE + J.NEW), ("lines", FE + J.NEW + LINES)):
        if c in want: te[c] = (te.E + np.where(h, C.Fit(tr, f, base="E")(te), 0)).clip(lower=0).values
    return te[[x for x in ("season", "week", "player_id", "position", "ppr", "sl", "es", "es_raw", "has_es", "ecr", "ep", "team", "now", "new", "lines") if x in te]]


def read(R, a, b, yrs, say=print):
    R = R[R.season.isin(yrs)].reset_index(drop=True); d, lo, hi, up, n = J.gap(R, a, b, AL); x, y, k = J.pairs(R, a, b); bad = []; t = ((R[a] - R.ppr) ** 2 - (R[b] - R.ppr) ** 2).groupby(R.season).mean()
    W = np.array([(lambda z: (z[0] * z[2], z[1] * z[2], z[2]))(J.pairs(q.reset_index(drop=True), a, b)) for _, q in R.groupby(["season", "week"])]); i = np.random.default_rng(153).integers(0, len(W), (2000, len(W))); c = (W[i, 0] - W[i, 1]).sum(1) / W[i, 2].sum(1); cl, ch = np.percentile(c, [100 * AL, 100 * (1 - AL)])
    say(f"  {yrs[0]}-{yrs[-1]}, {len(R)} games: squared error {((R[b] - R.ppr) ** 2).mean():.2f} to {((R[a] - R.ppr) ** 2).mean():.2f}, {d:+.3f} [97.5% {lo:+.3f}, {hi:+.3f}], lower in {up} of {n} seasons ({', '.join(f'{s} {v:+.2f}' for s, v in t.items())}); close calls {y:.2f} to {x:.2f} in 100, {x - y:+.2f} [{cl:+.2f}, {ch:+.2f}] ({k})")
    for p in C.POS: q = R[R.position == p].reset_index(drop=True); e, l, u, s, m = J.gap(q, a, b, AL); bad.append(l > 0); say(f"    {p} ({len(q)}): {e:+.3f} [{l:+.3f}, {u:+.3f}], {s} of {m}")
    return dict(d=d, lo=lo, hi=hi, up=up, calls=ch >= 0, worse=any(bad), t=t)


def points(R, say=print):
    r = read(R, "new", "now", OLD, say); q = R[R.season.isin(OLD) & ~((R.es_raw <= J.LATE[0]) & (R.sl >= J.LATE[1]))].reset_index(drop=True); e = J.gap(q, "new", "now", AL)[0]; say(f"    without late scratches: {e:+.3f}")
    v = {"its range under 0": r["hi"] < 0, "3 of 4 seasons": r["up"] >= 3, "no position shown worse": not r["worse"], "close calls not shown worse": r["calls"], "a gain without the late scratches": e < 0}; say("  " + "; ".join(f"{a}: {'yes' if b else 'NO'}" for a, b in v.items())); return all(v.values())
def stats(R, say=print):
    r = read(R, "lines", "new", OLD + NEW, say); a, b = (r["t"][list(y)].mean() for y in (OLD, NEW))
    v = {"its range under 0": r["hi"] < 0, f"{LEAST} or more": r["d"] <= -LEAST, "6 of 8 seasons": r["up"] >= 6, f"lower in both halves ({a:+.3f}, {b:+.3f})": a < 0 and b < 0, "no position shown worse": not r["worse"], "close calls not shown worse": r["calls"]}
    say("  " + "; ".join(f"{x}: {'yes' if y else 'NO'}" for x, y in v.items())); return all(v.values())


if __name__ == "__main__":
    print(stamp(__file__)); G, F = rows()
    if MODE == "--check":
        E = lines(); p = sum(E["e" + c[1:]] * w for c, w in WORTH.items()) - 2 * E.other; x = E[E.proj > 1]; d = (p[x.index] - x.proj).abs(); print(f"ESPN's stats added up against its own points, {len(x)} man-weeks over 1 point: off by {d.median():.3f} in the middle, {d.quantile(.95):.2f} at the 95th")
        g = G[G.has_es > 0]; print("the same stat at ESPN and at Sleeper: " + ", ".join(f"{c[2:]} {g['e' + c[1:]].corr(g[c]):.2f}" for c in IDS)); print("games and the share with an ESPN number: " + ", ".join(f"{s} {len(q)} ({q.has_es.mean():.1%})" for s, q in G.groupby("season"))); print("holes: " + str({k: round(v, 2) for k, v in J.holes(G).items()} or "none left")); sys.exit()
    if MODE == "--trial":      # made-up gaps: each man's taken from another of his position and season. The outcome of the second one moves with them by a little; nothing of ESPN's own points is printed
        r = np.random.default_rng(153)
        for what, k in (("no news in them", 0.), ("a little news in the targets and carries", .55), ("a fifth as much", .25))[slice(*map(int, PART)) if PART else slice(None)]:
            H = G.copy(); ix = H[H.has_es > 0].groupby(["season", "position"]).indices
            base = H[H.has_es > 0]; H.loc[base.index, LINES] = pd.concat([pd.DataFrame(q[LINES].values[r.permutation(len(q))], index=q.index, columns=LINES) for _, q in base.groupby(["season", "position"])]).loc[base.index].values
            z = 1.6 * H.d_rec_tgt + .6 * H.d_rush_att; H["ppr"] = H.ppr + k * z; print(f"-- {what}: the outcome moved by {(k * z).std():.2f} points, a perfect reader gains {((k * z) ** 2).mean():.3f}"); R = pd.concat([season(H, S, F, ("new", "lines")) for S in OLD + NEW]).reset_index(drop=True); ok = stats(R); print("  => " + ("passes" if ok else "no pass")); assert k == .25 or ok == (k > 0), what
        sys.exit()
    assert MODE == "--run"; out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "run once"; L = []; say = lambda *a: (print(*a, flush=True), L.append(" ".join(map(str, a)))); say(stamp(__file__))
    R = pd.concat([season(G, S, F) for S in OLD + NEW]).reset_index(drop=True); k = ["season", "week", "player_id"]; assert all((np.abs(R[a] - R[b]) > 1e-9).any() for a, b in (("new", "now"), ("lines", "new")))
    say("\nLOOK 1. ESPN's points on 2018-2021, the form J24 passed on 2022-2025, fitted on 2022-2025 alone"); say("LOOK 1: " + ("PASS" if points(R, say) else "no pass"))
    say("\nLOOK 2. ESPN's stat lines beside its points, against its points alone"); say("LOOK 2: " + ("PASS" if stats(R, say) else "no pass"))
    d = ((R.new - R.ppr) ** 2 - (R.now - R.ppr) ** 2).groupby(R.season).mean(); m, se = d.mean(), d.std(ddof=1) / len(d) ** .5; say(f"\nReport only. ESPN's points by season, all eight: {', '.join(f'{s} {v:+.2f}' for s, v in d.items())}; by seasons alone {m:+.3f} [95% {m - 2.365 * se:+.3f}, {m + 2.365 * se:+.3f}]")
    for nm, y in (("2018-2021", OLD), ("2022-2025", NEW)): q = R[R.season.isin(y) & (R.has_es > 0)]; say(f"  {nm}, squared error: Sleeper {((q.sl - q.ppr) ** 2).mean():.2f}, ESPN {((q.es - q.ppr) ** 2).mean():.2f}, ours {((q.now - q.ppr) ** 2).mean():.2f}, with ESPN's points {((q.new - q.ppr) ** 2).mean():.2f}, with its stat lines {((q['lines'] - q.ppr) ** 2).mean():.2f}")
    open(out, "w").write("\n".join(L) + "\n"); R.to_pickle(os.path.expanduser("~/proj_lab/where/lines.pkl"))
