"""J115: the player card's rest-of-season bar, by weeks left, against plain points a game, on the mended season files. PLAN.md has the rules.
usage: python3 finish_bar.py OLD_ROOT NEW_ROOT | --selftest OLD_ROOT NEW_ROOT"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [os.path.join(REPO, "scripts", "report")]
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np
import build_ranges as B
POS = ("RB", "WR", "TE"); BANDS = ("10+", "6-9", "2-5"); YEARS = range(2013, 2026)   # 2013: the first season with snap counts, which the forecast needs. 2026 isn't read
PART = [("top 6", lambda p: p[..., 0]), ("top 12", lambda p: p[..., :2].sum(-1)), ("top 24", lambda p: p[..., :3].sum(-1)), ("missed half", lambda p: p[..., 5])]
CUTS = [("2", 2, 2), ("3", 3, 3), ("4", 4, 4), ("5", 5, 5), ("6-9", 6, 9), ("10+", 10, 99)]
def rows_of(root, y):   # the builder's own rows (build_ranges.main), with the weeks left, his points a game and whether he played in his team's last game kept
    d, P, tcar, tw = B.season_rows(root, y); out = []; assert d.get("final"), y; LW = int(d["weeks"])
    for W in range(4, LW - 1):
        left = LW - W; need = max(2, math.ceil(left / 2)); ros = {}
        for pid, pos, rs in P:
            a = [r for r in rs if r["w"] > W]
            if len(a) >= need: ros[pid] = (pos, sum(r["pp"] for r in a) / len(a))
        rank = {}
        for pos in POS:
            for k, (pid, _) in enumerate(sorted([(i, v[1]) for i, v in ros.items() if v[0] == pos], key=lambda t: -t[1])): rank[pid] = k + 1
        for pid, pos, rs in P:
            g = [r for r in rs if r["w"] <= W]
            if len(g) < 3: continue
            two = sorted(w for w in tw[g[-1]["tm"]] if w <= W)[-2:]
            if g[-1]["w"] not in two: continue
            rk = rank.get(pid); t = 5 if rk is None else 0 if rk <= 6 else 1 if rk <= 12 else 2 if rk <= 24 else 3 if rk <= 36 else 4
            out.append((pos, left, B.forecast(pos, g, tcar), sum(r["pp"] for r in g) / len(g), t, y, g[-1]["w"] == two[-1], pid))
    return out
def look(T, pos, b, f):
    t = T[pos][b]; return [v / 100 for v in t["p"][max(0, min(int(round((f - t["lo"]) / B.STEP)), len(t["p"]) - 1))]]
def table(rows, k=2): return B.tables([(r[0], B.band(r[1]), r[k], r[4], r[5]) for r in rows])
def near(rows):   # one table for each of 2, 3, 4 and 5 weeks left, from the rows one week either side
    out = {}
    for L in (2, 3, 4, 5):
        R = [r for r in rows if abs(r[1] - L) <= 1]; out[L] = B.tables([(r[0], b, r[2], r[4], r[5]) for r in R for b in BANDS])
    return out
def bars(old, new):
    """every graded row's six shares under each bar, and the base rates at his position and that many weeks left"""
    keep = {k: [] for k in ("live", "mended", "ppg", "near", "base")}; te = []
    for s in YEARS:
        tr_o = [r for r in old if r[5] != s and r[5] >= 2016]; tr = [r for r in new if r[5] != s]; now = [r for r in new if r[5] == s]
        T = dict(live=table(tr_o), mended=table(tr), ppg=table(tr, 3)); N = near(tr); base = {}
        for r in tr: base.setdefault((r[0], r[1]), np.zeros(6))[r[4]] += 1
        for r in now:
            b = B.band(r[1]); f = max(0, r[2]); keep["live"].append(look(T["live"], r[0], b, f)); keep["mended"].append(look(T["mended"], r[0], b, f)); keep["ppg"].append(look(T["ppg"], r[0], b, max(0, r[3])))
            keep["near"].append(look(N[r[1]], r[0], "2-5", f) if r[1] <= 5 else keep["mended"][-1]); q = base.get((r[0], r[1]), base.get((r[0], r[1] - 1))); keep["base"].append(q / q.sum())
        te += now
    return {k: np.array(v) for k, v in keep.items()}, te
def honest(P, Y, m):
    """for each part: average miss of said against did over 20-point steps with 100+ rows, the worst step, and the steps"""
    out = {}
    for nm, f in PART:
        p, y = f(P[m]), f(Y[m]); s = np.minimum((p * 100 + 1e-9) // 20, 4); st = [(100 * p[s == k].mean(), 100 * y[s == k].mean(), int((s == k).sum())) for k in range(5) if (s == k).sum() >= 100]
        out[nm] = (sum(abs(a - b) * n for a, b, n in st) / sum(n for *_, n in st), max((abs(a - b) for a, b, n in st)), st)
    return out, all(v[0] <= 5 and v[1] <= 10 for v in out.values())
def pair(a, b, Y, yr, m=None, seed=115):
    m = np.ones(len(Y), bool) if m is None else m; d = ((a - Y) ** 2).sum(1) - ((b - Y) ** 2).sum(1); ys = np.array(sorted(set(yr[m]))); s = np.array([d[m & (yr == y)].sum() for y in ys]); n = np.array([(m & (yr == y)).sum() for y in ys])
    ix = np.random.default_rng(seed).integers(0, len(ys), (4000, len(ys))); q = s[ix].sum(1) / n[ix].sum(1); return s.sum() / n.sum(), *np.percentile(q, [0.85, 99.15]), int((s / n < 0).sum()), len(ys)
def show(P, Y, left, last, nm):
    print(f"\n{nm}: said and did, in 20-point steps")
    for lab, lo, hi in CUTS:
        m = (left >= lo) & (left <= hi); H, ok = honest(P, Y, m); print(f"  {lab:>4s} weeks left, {m.sum():6d} player-weeks: {'HONEST' if ok else 'NOT HONEST'}")
        for k, (av, w, st) in H.items(): print(f"        {k:11s} off {av:4.1f} on average, {w:4.1f} at worst | " + " | ".join(f"{a:.0f} said {b:.0f} did ({n})" for a, b, n in st))
        q = m & last; f = PART[3][1]; print(f"        missed half, men who played in their team's last game ({q.sum()}): said {100 * f(P[q]).mean():.1f}, did {100 * f(Y[q]).mean():.1f}")
def main(old_root, new_root):
    old = [r for y in range(2016, 2026) for r in rows_of(old_root, y)]; new = [r for y in YEARS for r in rows_of(new_root, y)]
    P, te = bars(old, new); Y = np.eye(6)[[r[4] for r in te]]; yr = np.array([r[5] for r in te]); left = np.array([r[1] for r in te]); last = np.array([r[6] for r in te])
    print(f"J115. {len(te)} player-weeks, {len(set(yr))} seasons {yr.min()}-{yr.max()}, RB / WR / TE, Weeks 4 to the last but two, mended files; {len(set((r[5], r[7]) for r in te))} player-seasons; shipped files' rows {len(old)} (2016-2025)")
    for k in ("mended", "ppg", "near", "live"):
        ch = (np.abs(P[k] - P["mended"]).sum(1) > 0).sum(); print(f"  {k:6s} rows that differ from mended: {ch}"); assert k == "mended" or ch > 0, "a bar that changes nothing"
    sq = lambda k, m: ((P[k][m] - Y[m]) ** 2).sum(1).mean(); al = np.ones(len(Y), bool)
    print("\nSquared error over the six parts, and how much lower than the base rates at his position and that many weeks left")
    for lab, m in [("all", al)] + [(l, (left >= a) & (left <= b)) for l, a, b in CUTS]: print(f"  {lab:>4s} n {m.sum():6d} base {sq('base', m):.4f} | " + " | ".join(f"{k} {sq(k, m):.4f} ({100 * (1 - sq(k, m) / sq('base', m)):+.1f}%)" for k in ("live", "mended", "ppg", "near")))
    show(P["live"], Y, left, last, "LIVE")
    print("\nThe three looks (difference in squared error, below 0 = the first is better; 98.3% range, seasons drawn)"); short = left <= 5; R = {}
    for nm, a, b, m in (("1 mended against ppg", "mended", "ppg", al), ("2 near against mended, 2-5 weeks left", "near", "mended", short), ("3 mended against live", "mended", "live", al)):
        d, lo, hi, w, n = R[nm[0]] = pair(P[a], P[b], Y, yr, m); print(f"  {nm:40s} {d:+.5f} [{lo:+.5f}, {hi:+.5f}], better in {w} of {n}")
    r1, r2, r3 = R["1"], R["2"], R["3"]
    print("  look 1:", "the Role Forecast earns its place" if r1[2] < 0 and r1[3] >= 9 else "points a game takes it over in January" if r1[1] > 0 else "level: the list says so")
    take = r2[2] < 0 and r2[3] >= 9; print("  look 2:", "passes" if take else "doesn't pass"); print("  look 3:", "stays on the shipped files" if r3[1] > 0 else "January's rebuild goes on the mended files")
    best = "near" if take else "mended"; best = "ppg" if r1[1] > 0 else best; best = "live" if r3[1] > 0 and best == "mended" else best
    show(P[best], Y, left, last, f"JANUARY'S BAR ({best})")
def selftest(old_root, new_root):
    rng = np.random.default_rng(1); old = [r for y in range(2016, 2026) for r in rows_of(old_root, y)][::4]; new = [r for y in YEARS for r in rows_of(new_root, y)][::4]; n = 0
    def ok(nm, c):
        nonlocal n; assert c, nm; n += 1; print("ok  ", nm)
    P, te = bars(old, new); left = np.array([r[1] for r in te]); yr = np.array([r[5] for r in te])
    ok("every bar's shares add to 1", all(abs(v.sum(1) - 1).max() < 1e-9 for v in P.values())); ok("no 2026 row", yr.max() == 2025 and yr.min() == 2013)
    c = P["mended"].cumsum(1); fake = np.eye(6)[(rng.random(len(te))[:, None] > c).sum(1).clip(0, 5)]; m = left <= 5
    ok("results dealt by the bar itself read as honest", honest(P["mended"], fake, m)[1]); d = pair(P["mended"], P["base"], fake, yr); ok("and the bar beats the base rates on them", d[2] < 0 and d[3] == 13)
    hot = P["mended"].copy(); hot[:, 0] = hot[:, 0] + .5 * hot[:, 1:5].sum(1); hot[:, 1:5] *= .5; ok("a bar that is too sure of a top 6 reads as not honest", not honest(hot, fake, m)[1]); d = pair(hot, P["mended"], fake, yr); ok("and loses to the right one", d[1] > 0 and d[3] == 0)
    sh = fake[rng.permutation(len(fake))]; d = pair(P["mended"], P["base"], sh, yr); ok("on shuffled results the bar loses to the base rates", d[1] > 0)
    a = rows_of(new_root, 2025); L = max(r[1] for r in a); ok("weeks left run from 2 to 14 in an 18-week season", L == 14 and min(r[1] for r in a) == 2)
    # the builder's own rows, row for row
    B.ROOT = old_root; got = []; g0 = B.grade; B.grade = lambda rows: got.extend(rows); av = sys.argv; sys.argv = ["x", old_root, "--grade"]
    try: B.main()
    finally: B.grade = g0; sys.argv = av
    mine = [(r[0], B.band(r[1]), r[2], r[4], r[5]) for y in range(2016, 2026) for r in rows_of(old_root, y)]; got = [(r[0], r[1] if isinstance(r[1], str) else B.band(r[1]), *r[2:]) for r in got if r[4] >= 2016];   # (after the run) the builder's rows carry the weeks left since J115
    ok(f"the rows are the builder's own ({len(mine)})", mine == got); print(f"{n} of {n}")
if __name__ == "__main__":
    st = "--selftest" in ARGS; A = [os.path.expanduser(a) for a in ARGS if a != "--selftest"]; assert len(A) == 2, __doc__
    (selftest if st else main)(*A)
