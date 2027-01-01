#!/usr/bin/env python3
"""J144 (PLAN.md): when KeepTradeCut and FantasyCalc disagree on a player, which price moves? usage: python3 lab.py SIGNAL_LOG_DIR {--selftest|--run}      --run: once; out/run.txt"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; from season_final import once
AHEAD, LEAST, BACK, DRAWS = 14, 1000, (2, 5), 4000      # N332


def read(d):
    r = []
    for f in sorted(glob.glob(f"{d}/2026-*.json")):
        x = json.load(open(f)); day = pd.Timestamp(x["date"])
        r += [(day, p["sid"], p["pos"], float(p["ktc_sf"]), float(p["fc_sf"])) for p in x["players"] if p.get("sid") and p["pos"] in ("QB", "RB", "WR", "TE") and (p.get("ktc_sf") or 0) > 0 and (p.get("fc_sf") or 0) > 0]
    return pd.DataFrame(r, columns=["day", "sid", "pos", "k", "f"]).drop_duplicates(["day", "sid"])


def line(x, y, pos):
    """y less a smooth line in x and the position, over one day's players"""
    c = x - x.mean(); X = np.column_stack([c, c ** 2, *[(pos == p).astype(float) for p in ("QB", "RB", "WR", "TE")]]); return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]


def rows(D):
    days = sorted(D.day.unique()); by = {d: x.set_index("sid") for d, x in D.groupby("day")}; out = []
    for d in days:
        e = d + pd.Timedelta(days=AHEAD); b = [q for q in days if BACK[0] <= (d - q).days <= BACK[1]]
        if e not in by or not b: continue
        o, s, t = by[b[-1]], by[d], by[e]; i = o.index.intersection(s.index).intersection(t.index); o, s, t = o.loc[i], s.loc[i], t.loc[i]; m = (o.k >= LEAST) & (o.f >= LEAST); o, s, t = o[m], s[m], t[m]; p = o.pos.values; g = line(np.log(o.f.values), np.log(o.k.values), p); lv = (np.log(o.f.values) + np.log(o.k.values)) / 2
        out.append(pd.DataFrame({"day": d, "sid": o.index, "g": g, "dk": line(lv, np.log(t.k.values / s.k.values), p), "df": line(lv, np.log(t.f.values / s.f.values), p)}))
    return pd.concat(out, ignore_index=True)


def slopes(R):
    """each list's move on the gap, and 97.5% ranges, drawing players"""
    a = R.assign(gg=R.g ** 2, gk=R.g * R.dk, gf=R.g * R["df"]).groupby("sid")[["gg", "gk", "gf"]].sum().values; w = a[np.random.default_rng(7).integers(0, len(a), (DRAWS, len(a)))].sum(1); s = a.sum(0); return {n: (s[j] / s[0], *np.percentile(w[:, j] / w[:, 0], [1.25, 98.75])) for n, j in (("KeepTradeCut", 1), ("FantasyCalc", 2))}


def show(D):
    R = rows(D); days = sorted(R.day.unique()); h = days[len(days) // 2]; S, A, B = slopes(R), slopes(R[R.day < h]), slopes(R[R.day >= h]); big = R.g.abs() >= np.log(1.2); res = {}
    print(f"{D.day.nunique()} days on file, {D.day.min():%b %d} to {D.day.max():%b %d}; {len(days)} start days, {len(R)} rows of {R.sid.nunique()} players; 20% apart or more: {100 * big.mean():.0f} in 100 rows; the middle gap {100 * (np.exp(R.g.abs().median()) - 1):.0f}%")
    for n, sign in (("KeepTradeCut", -1), ("FantasyCalc", 1)): v, lo, hi = S[n]; res[n] = bool((hi < 0 if sign < 0 else lo > 0) and np.sign(A[n][0]) == np.sign(B[n][0]) == sign); print(f"  {n}'s move in {AHEAD} days on the gap: {v:+.3f} [97.5% {lo:+.3f}, {hi:+.3f}] | first half {A[n][0]:+.3f}, second {B[n][0]:+.3f} -> {'shown to come toward the other' if res[n] else 'not shown'}")
    print(f"  of a gap, gone after {AHEAD} days: {100 * (S['FantasyCalc'][0] - S['KeepTradeCut'][0]):.0f} in 100: {-100 * S['KeepTradeCut'][0]:.0f} by KeepTradeCut, {100 * S['FantasyCalc'][0]:.0f} by FantasyCalc"); return res


def selftest():
    r = np.random.default_rng(3); bad = 0
    for kf, ff, want in ((0, 0, (False, False)), (.25, 0, (True, False)), (0, .25, (False, True))):      # how much of the gap each closes in 14 days
        n = 200; pos = np.array(["QB", "RB", "WR", "TE"])[r.integers(0, 4, n)]; f = r.uniform(7, 9.2, n); k = .9 * f + .8 + r.normal(0, .12, n); out = []
        for d in range(37):
            g = k - (.9 * f + .8); k = k - kf / 14 * g + r.normal(0, .012, n); f = f + ff / 14 * g / .9 + r.normal(0, .012, n); out.append(pd.DataFrame({"day": pd.Timestamp("2026-11-25") + pd.Timedelta(days=d), "sid": [str(i) for i in range(n)], "pos": pos, "k": np.exp(k + r.normal(0, .02, n)), "f": np.exp(f + r.normal(0, .02, n))}))
        s = show(pd.concat(out)); got = (s["KeepTradeCut"], s["FantasyCalc"]); bad += got != want; print("ok" if got == want else "FAIL", "planted", kf, ff, "->", got)
    print("all passed" if not bad else f"{bad} failed"); sys.exit(bool(bad))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--selftest", "--run"): sys.exit(__doc__)
    if sys.argv[2] == "--selftest": selftest()
    with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); show(read(sys.argv[1]))
