"""PLAN.md: weather in the shown projection. python3 run.py WX_RAW LAB_DIR [--shuffle] [--kd]   (--shuffle: each outdoor game gets another game's weather, to try the code without seeing a result)
WX_RAW = ../weather_report's raw folder; LAB_DIR = ../stack_lab's working folder (stack.pkl from build_stack.py; nocons.pkl; kd/table.pkl from ../kdst_v2/forms.py)."""
import contextlib, io, os, runpy, sys
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RAW, LAB = sys.argv[1], sys.argv[2]; SHUF, KD = "--shuffle" in sys.argv, "--kd" in sys.argv; NB, SEED, TIMES = 3000, 20261223, 200
os.environ["LAB_DIR"] = LAB; sys.path[:0] = [os.path.join(HERE, "..", "stack_lab"), os.path.join(HERE, "..", "weather_report")]
with contextlib.redirect_stdout(io.StringIO()):
    argv = sys.argv; sys.argv = ["parts.py", RAW]; W = runpy.run_path(os.path.join(HERE, "..", "weather_report", "parts.py")); sys.argv = argv
g, known, terms, X, sea, use, solve, gm, TEAM = W["g"], W["known"].to_numpy(), W["terms"], W["X"], W["sea"], W["use"], W["solve"], W["L"]["gm"], W["L"]["TEAM"]; NM = [n for n, _ in terms]
FAM = {"falls": ["little", "rain", "heavy", "snow", "deep"], "wind": ["w10", "w20"], "temp": ["cold", "bitter", "hot"]}; F = list(FAM); rng = np.random.default_rng(SEED); lines = []


def say(*a): s = " ".join(str(x) for x in a); print(s, flush=True); lines.append(s)


# --- each game's parts: as measured, and by a forecast (the Weather tab's rule)
MEAS = {n: m.to_numpy().astype(float) for n, m in terms}


def called(mm, snow, wind, temp, pop):
    """the tab's classes from a forecast: mm of rain, cm of snow, average mph, average °F, highest chance (NaN = not on file)"""
    pop = np.where(np.isnan(pop), -1, pop); snow = np.nan_to_num(snow); tot = mm + snow / 0.7; wet, damp = (tot >= 1) | (pop >= 50), (tot >= 0.2) | (pop >= 30)
    white = np.where(temp <= 34, wet | damp, snow / 0.7 > tot / 2); inch = np.where(white, np.where(snow > 0, snow, tot) / 2.54, 0); ok = ~(np.isnan(mm) | np.isnan(wind) | np.isnan(temp))
    deep = white & (inch >= 0.5); c = {"deep": deep, "snow": white & ~deep & (wet | (snow >= 0.1)), "heavy": ~white & (tot >= 6), "rain": ~white & (tot < 6) & wet, "little": ~white & ~wet & damp,
                                       "w20": wind >= 20, "w10": (wind >= 10) & (wind < 20), "bitter": temp <= 20, "cold": (temp > 20) & (temp <= 32), "hot": temp > 85}
    return {k: (v & ok).astype(float) for k, v in c.items()}, ok


out = g.roof.isin(["outdoors", "open"]).to_numpy(); num = lambda d, c: g.game_id.map(d.drop_duplicates("game_id").set_index("game_id")[c]).to_numpy(float) if c in d else np.full(len(g), np.nan)
hf, pr = pd.read_csv(f"{RAW}/weather_hforecast.csv.gz"), pd.read_csv(f"{RAW}/weather_prevrun.csv.gz"); FC = {}
for nm, d, s in (("game day", hf, ""), ("a day ahead", pr, "_d1")):
    c, ok = called(num(d, "rain_mm" + s), num(d, "snow_cm" + s), num(d, "wind_mph" + s), num(d, "temp_f" + s), num(d, "pop_max" + s)); ok = ok & out & (g.season >= (2022 if s == "" else 2024)).to_numpy()
    FC[nm] = ({k: v * ok for k, v in c.items()}, ok)
if SHUF:   # another outdoor game's weather, the forecast with its own measured weather, within the season
    p = np.arange(len(g))
    for y in np.unique(g.season):
        i = np.flatnonzero((g.season == y).to_numpy() & known); p[i] = rng.permutation(i)
    MEAS = {k: v[p] if k != "indoors" else v for k, v in MEAS.items()}; FC = {k: ({a: b[p] for a, b in c.items()}, ok[p]) for k, (c, ok) in FC.items()}
PART = {}


def part(pos, S):
    """each kind of weather's change at a position (a fraction), fit on the seasons before S"""
    if (pos, S) not in PART: PART[pos, S] = dict(zip(NM, solve(X, pos, (sea < S).astype(float))[1:]))
    return PART[pos, S]


def change(cls, pos, S): b = part(pos, S); return np.column_stack([sum(cls[t] * b[t] for t in FAM[f]) for f in F])   # games x families


def held(which, S, pos="pass"):
    """how much of the forecast's change comes true: every forecast season but S, games with both (S = 2027: all of them)"""
    c, ok = FC[which]; q = ok & known & (g.season != S).to_numpy(); a, b = change(MEAS, pos, S)[q], change(c, pos, S)[q]; return np.clip((a * b).sum(0) / np.maximum((b * b).sum(0), 1e-12), 0, 1)


def left(D, S, first):
    """what the shown number still misses, by family: seasons first..S-1, measured weather"""
    t = D[(D.season >= first) & (D.season < S) & D.seen]; A = [t.s * (t.pos == p) for p in t.pos.unique()] + [t.s * t[f"m_{f}"] for f in F]; return np.clip(np.linalg.lstsq(np.column_stack(A), (t.y - t.s).to_numpy(), rcond=None)[0][-len(F):], 0, 1)


def attach(D, seasons, forecasts=True):
    """D: season, game, pos, s (shown), y (actual). Adds each row's changes, measured and called"""
    D = D.reset_index(drop=True); gi = D.game.to_numpy(); D["seen"] = known[gi] | ~out[gi]
    for f in F: D[f"m_{f}"] = 0.0
    for w in FC: D[f"has_{w}"] = FC[w][1][gi] | ~out[gi]; D[[f"{w}_{f}" for f in F]] = 0.0
    for (S, p), i in D.groupby(["season", "pos"]).groups.items():
        k = np.asarray(i); D.loc[k, [f"m_{f}" for f in F]] = change(MEAS, p, S)[gi[k]]
        for w in FC: D.loc[k, [f"{w}_{f}" for f in F]] = change(FC[w][0], p, S)[gi[k]]
    return D


def score(D, col, years, first, fams, hp="pass"):
    """walk-forward: the moved number for the seasons in years. col: 'm' (measured), or a forecast"""
    R = []; info = {}
    for S in years:
        t = D[(D.season == S) & (D.seen if col == "m" else D[f"has_{col}"])].copy(); l = left(D, S, first); h = np.ones(len(F)) if col == "m" else held(col, S, hp); w = l * h * np.array([f in fams for f in F]); info[S] = (l, h)
        t["n"] = t.s * (1 + t[[f"{col}_{f}" for f in F]].to_numpy() @ w); R.append(t)
    return pd.concat(R), info


def rng95(d, t, lo=2.5):
    best = None
    for k in (t.game, t.season * 100 + t.week):
        q = pd.DataFrame({"k": k.to_numpy(), "d": d.to_numpy()}).groupby("k").d.agg(["sum", "size"]).to_numpy(float); ix = rng.integers(0, len(q), (NB, len(q))); b = q[ix, 0].sum(1) / q[ix, 1].sum(1); r = np.percentile(b, [lo, 100 - lo])
        if best is None or r[1] - r[0] > best[1] - best[0]: best = (r[0], r[1])
    return best


def pairs(t, a, b):
    """start / sit pairs of the same week and position, both shown 5+: share ordered right"""
    n = ra = rb = 0
    for _, q in t[t.s >= 5].groupby(["season", "week", "pos"]):
        i, j = np.triu_indices(len(q), 1); y, A, B = q.y.to_numpy(), q[a].to_numpy(), q[b].to_numpy(); d = y[i] - y[j]; k = d != 0; n += k.sum(); ra += (np.sign(A[i] - A[j]) == np.sign(d))[k].sum(); rb += (np.sign(B[i] - B[j]) == np.sign(d))[k].sum()
    return 100 * ra / n, 100 * rb / n, n


def report(title, t, info):
    d = (t.n - t.y) ** 2 - (t.s - t.y) ** 2; r = rng95(d, t); mv = (t.n / t.s - 1).abs() >= 0.005; ys = sorted(t.season.unique()); by = [d[t.season == y].mean() for y in ys]; a = (t.n - t.y).abs() - (t.s - t.y).abs(); up = sum(x < 0 for x in by)
    say(f"\n{title}: {len(t):,} rows, {t.game.nunique():,} games; {int(mv.sum()):,} rows in {t[mv].game.nunique()} games moved 0.5% or more")
    say(f"   squared error {d.mean():+.4f} [{r[0]:+.4f}, {r[1]:+.4f}], better in {up} of {len(ys)} seasons ({' '.join(f'{y}:{x:+.3f}' for y, x in zip(ys, by))}); absolute error {a.mean():+.4f}")
    if mv.any(): say(f"   on the rows it moves: squared error {d[mv].mean():+.3f}, absolute {a[mv].mean():+.3f}; shown minus actual {(t.s - t.y)[mv].mean():+.2f} before, {(t.n - t.y)[mv].mean():+.2f} after; {(t.s - t.y)[~mv].mean():+.2f} on the rest; moved by {100 * (t.n / t.s - 1)[mv].mean():+.1f}% on average")
    # both sides levelled on the rows it doesn't move (season by position), so a number that runs high everywhere can't pass for a weather gain
    k = [t.season, t.pos]; z = t.y.where(~mv).groupby(k).transform("sum") / t.s.where(~mv).groupby(k).transform("sum"); dl = ((t.n * z - t.y) ** 2 - (t.s * z - t.y) ** 2); rl = rng95(dl, t); say(f"   levelled: squared error {dl.mean():+.4f} [{rl[0]:+.4f}, {rl[1]:+.4f}]")
    bad = []
    for p in t.pos.unique():
        q = t.pos == p; x = rng95(d[q], t[q]); bad.append(x[0] > 0); say(f"   {p}: {d[q].mean():+.4f} [{x[0]:+.4f}, {x[1]:+.4f}], absolute {a[q].mean():+.4f}, n {int(q.sum()):,}")
    if t.pos.nunique() > 1: x = pairs(t, "n", "s"); say(f"   start/sit pairs ordered right: {x[0]:.2f}% against {x[1]:.2f}% ({x[2]:,} pairs)")
    say("   left / held by season (" + ", ".join(F) + "): " + "; ".join(f"{S} {'/'.join(f'{v:.2f}' for v in l)} x {'/'.join(f'{v:.2f}' for v in h)}" for S, (l, h) in info.items()))
    return dict(d=d.mean(), lo=r[0], hi=r[1], up=up, n=len(ys), bad=any(bad), dl=dl.mean())


def verdict(nm, one, two, need1):
    a = two["hi"] < 0 and two["up"] >= 4 and not two["bad"] and two["dl"] < 0; b = one["hi"] < 0 and one["up"] >= need1 and not one["bad"] and one["dl"] < 0 and two["d"] < 0 and two["up"] >= 3 and not two["bad"] and two["dl"] < 0
    say(f"=> {nm}: " + ("PROVEN ON FORECASTS" if a else "PROVEN ON THE WEATHER THAT FELL, FORECASTS AGREE" if b else "DOES NOT QUALIFY")); return a or b


def null(D, runs, times):
    """how often another outdoor game's weather does as well as its own: runs = {name: (col, years, first, families, position for held, real change)}"""
    global MEAS, FC
    M0, F0 = MEAS, FC; hit = {k: [] for k in runs}; base = D.drop(columns=[c for c in D if c.startswith(("m_", "has_", "seen")) or c.startswith(tuple(f"{w}_" for w in FC))])
    for _ in range(times):
        q = np.arange(len(g))
        for y in np.unique(g.season): i = np.flatnonzero((g.season == y).to_numpy() & known); q[i] = rng.permutation(i)
        MEAS = {k: v[q] if k != "indoors" else v for k, v in M0.items()}; FC = {k: ({a: b[q] for a, b in c.items()}, ok[q]) for k, (c, ok) in F0.items()}; E = attach(base.copy(), None)
        for k, (col, ys, first, fam, hp, _) in runs.items(): t, _i = score(E, col, ys, first, fam, hp); hit[k].append(((t.n - t.y) ** 2 - (t.s - t.y) ** 2).mean())
    MEAS, FC = M0, F0
    for k, v in hit.items(): v = np.array(v); say(f"   shuffled {times} times, {k}: average {v.mean():+.4f}, middle 95% [{np.percentile(v, 2.5):+.4f}, {np.percentile(v, 97.5):+.4f}]; as good as the real {runs[k][5]:+.4f} in {int((v <= runs[k][5]).sum())}")


def games(D): k = gm.drop_duplicates(["season", "week", "team"]).set_index(["season", "week", "team"]).game; return D.assign(game=[k.get(x, -1) for x in zip(D.season, D.week, D.team.replace(TEAM))]).query("game >= 0")


say(f"# weather in the shown projection{' — SHUFFLED WEATHER, a trial of the code' if SHUF else ''}; seasons as printed; ranges 95% (k = 2), 3,000 draws of whole games or season-weeks, the wider")
if not KD:
    from slib import load
    G = load(); D = games(pd.DataFrame({"season": G.season, "week": G.week, "team": G.team, "pid": G.player_id, "pos": G.position, "s": G.inc, "y": G.ppr})); D = attach(D[D.s > 0], None); say(f"rows: {len(D):,} player-games 2018 to 2026 Week {int(D[D.season == 2026].week.max())}, QB / RB / WR / TE with a Sleeper projection above 0, on the field; shown = the fixed blend")
    ok, T2, SHOWN = {}, {}, {}
    for nm, fam in (("A, all three families", F), ("R, what falls only", ["falls"])):
        one = report(f"## {nm}. Test 1, measured weather 2020-2026", *score(D, "m", range(2020, 2027), 2018, fam)); t2, i2 = score(D, "game day", range(2022, 2027), 2018, fam); two = report(f"## {nm}. Test 2, game-day forecasts 2022-2026", t2, i2)
        three = report(f"## {nm}. Test 3, forecasts a day ahead 2024-2026", *score(D, "a day ahead", range(2024, 2027), 2018, fam)); ok[nm] = verdict(nm, one, two, 5); T2[nm] = (two, three, one, fam); SHOWN[nm] = t2; say(f"   a day ahead: {'not worse than no change' if three['d'] <= 0 else 'WORSE than no change'}")
    if not SHUF: null(D, {f"{nm.split(',')[0]} test {i}": (c, ys, 2018, fam, "pass", r["d"]) for nm, (two, three, one, fam) in T2.items() for i, c, ys, r in ((1, "m", range(2020, 2027), one), (2, "game day", range(2022, 2027), two))}, TIMES)
    won = [n for n in ok if ok[n]]; win = min(won, key=lambda n: T2[n][0]["d"]) if won else None; say(f"\nchosen: {win}")
    p = os.path.join(LAB, "nocons.pkl")
    if os.path.exists(p):
        Z = pd.read_pickle(p); Z = Z.set_index(["player_id", "season", "week"])["E+ model, ranks missing"]
        for nm, t in SHOWN.items():
            q = t.assign(z=[Z.get(k, np.nan) for k in zip(t.pid, t.season, t.week)]).dropna(subset=["z"]); q = q[q.z > 0]; q = q.assign(n=q.z * q.n / q.s, s=q.z); report(f"## {nm}. The shipped form, game-day forecasts 2022-2026", q, {})
    l, hg, hd = left(D, 2027, 2018), held("game day", 2027), held("a day ahead", 2027); say("\nfit on every season: left " + "/".join(f"{x:.3f}" for x in l) + "; held, game day " + "/".join(f"{x:.3f}" for x in hg) + "; held, a day ahead " + "/".join(f"{x:.3f}" for x in hd) + "   (" + ", ".join(F) + ")")
else:
    sys.path.insert(0, os.path.join(HERE, "..", "kdst_v2")); os.environ.setdefault("RAW_DIR", LAB); T = pd.read_pickle(f"{LAB}/kd/table.pkl"); from forms import walk
    T["new_k"] = walk(T, "k", range(2004, 2027)); K = {"K": ("k", "new_k"), "DST": ("d", "live_d")}
    for pos, (y, s) in K.items():
        t = T[T.season.between(2004, 2026) & T[y].notna() & T[s].notna()]; D = games(pd.DataFrame({"season": t.season, "week": t.week, "team": t.tm, "pid": t.tm, "pos": pos, "s": t[s], "y": t[y]})); D = attach(D[D.s > 0], None)
        say(f"\n### {'Kickers' if pos == 'K' else 'D/ST'}: {len(D):,} team-games 2004 to 2026 Week {int(D[D.season == 2026].week.max())}, Weeks 3+; shown = {'K2' if pos == 'K' else 'the live formula'}")
        one = report("## Test 1, measured weather 2010-2026", *score(D, "m", range(2010, 2027), 2004, F, pos)); two = report("## Test 2, game-day forecasts 2022-2026", *score(D, "game day", range(2022, 2027), 2004, F, pos)); three = report("## Test 3, forecasts a day ahead 2024-2026", *score(D, "a day ahead", range(2024, 2027), 2004, F, pos))
        if not SHUF: null(D, {"test 1": ("m", range(2010, 2027), 2004, F, pos, one["d"]), "test 2": ("game day", range(2022, 2027), 2004, F, pos, two["d"])}, TIMES)
        verdict("Kickers" if pos == "K" else "D/ST", one, two, 11); say(f"   a day ahead: {'not worse than no change' if three['d'] <= 0 else 'WORSE than no change'}")
        l, hg, hd = left(D, 2027, 2004), held("game day", 2027, pos), held("a day ahead", 2027, pos); say("fit on every season: left " + "/".join(f"{x:.3f}" for x in l) + "; held, game day " + "/".join(f"{x:.3f}" for x in hg) + "; held, a day ahead " + "/".join(f"{x:.3f}" for x in hd) + "   (" + ", ".join(F) + ")")
if not SHUF: open(os.path.join(HERE, "out", "kdst.txt" if KD else "skill.txt"), "w").write("\n".join(lines) + "\n")
